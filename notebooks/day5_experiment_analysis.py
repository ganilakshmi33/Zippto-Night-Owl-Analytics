import pandas as pd
import os

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")

file_path = os.path.join(
    BASE_DIR,
    "data",
    "raw",
    "experiment_assignment.csv"
)

experiment = pd.read_csv(file_path)

print("========== EXPERIMENT DATA ==========")
print(experiment.head(10))

print("\nColumns:")
print(experiment.columns.tolist())

print("\nData Types:")
print(experiment.dtypes)

print("\nMissing Values:")
print(experiment.isnull().sum())

print("\nTotal Rows:", len(experiment))

print("\n========== RANDOMIZATION CHECK ==========")

print("\nExperiment Group Counts:")
print(experiment["experiment_group"].value_counts())

print("\nExperiment Group Percentages:")
print(
    experiment["experiment_group"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

print("\nUnique Customers:", experiment["customer_id"].nunique())
print("Duplicate Customer IDs:", experiment["customer_id"].duplicated().sum())

print("\n========== CLEANED ORDERS INSPECTION ==========")

cleaned_path = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "cleaned_orders.csv"
)

orders = pd.read_csv(cleaned_path)

print("Total Rows:", len(orders))
print("\nColumns:")
print(orders.columns.tolist())

print("\nSample Data:")
print(orders.head(5))

print("\n========== NIGHT ORDERS PER CUSTOMER ==========")

# Convert timestamp to datetime
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

# Filter valid night orders since launch
night_orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["is_test"] == False) &
    (orders["created_at_ist"] >= "2026-09-28") &
    (orders["created_at_ist"].dt.hour < 4)
].copy()

# Count night orders per customer
customer_orders = (
    night_orders.groupby("customer_id")
    .size()
    .reset_index(name="night_orders")
)

# Include customers with zero night orders
experiment_results = experiment.merge(
    customer_orders,
    on="customer_id",
    how="left"
)

experiment_results["night_orders"] = (
    experiment_results["night_orders"].fillna(0)
)

# Compare experiment groups
group_results = (
    experiment_results.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "nunique"),
        total_night_orders=("night_orders", "sum"),
        avg_night_orders=("night_orders", "mean")
    )
    .reset_index()
)

print(group_results)

from scipy.stats import mannwhitneyu

print("\n========== STATISTICAL SIGNIFICANCE TEST ==========")

control = experiment_results.loc[
    experiment_results["experiment_group"] == "control",
    "night_orders"
]

treatment = experiment_results.loc[
    experiment_results["experiment_group"] == "free_delivery",
    "night_orders"
]

statistic, p_value = mannwhitneyu(
    treatment,
    control,
    alternative="two-sided"
)

print("Mann-Whitney U Statistic:", statistic)
print("P-value:", p_value)

if p_value < 0.05:
    print("Result: Statistically Significant")
else:
    print("Result: Not Statistically Significant")

    print("\n========== CONVERSION RATE COMPARISON ==========")

experiment_results["converted"] = (
    experiment_results["night_orders"] > 0
)

conversion_results = (
    experiment_results.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "nunique"),
        converted_users=("converted", "sum")
    )
    .reset_index()
)

conversion_results["conversion_rate"] = (
    conversion_results["converted_users"] /
    conversion_results["assigned_users"] * 100
)

print(conversion_results)
print("\n========== AOV COMPARISON ==========")

# Merge experiment groups with night order details
aov_data = night_orders.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

aov_results = (
    aov_data.groupby("experiment_group")
    .agg(
        total_orders=("order_id", "count"),
        total_gmv=("gmv", "sum")
    )
    .reset_index()
)

aov_results["AOV"] = (
    aov_results["total_gmv"] /
    aov_results["total_orders"]
)

print(aov_results)

import json

print("\n========== CONTRIBUTION MARGIN COMPARISON ==========")

# Load cost files
with open(os.path.join(RAW_DIR, "cost_sheet.json")) as f:
    costs = json.load(f)

rider = pd.read_csv(
    os.path.join(RAW_DIR, "cost_rider_by_hour.csv")
)

stores = pd.read_csv(
    os.path.join(RAW_DIR, "stores.csv")
)

# Prepare all valid night orders
cm_orders = orders.copy()

cm_orders["created_at_ist"] = pd.to_datetime(
    cm_orders["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

cm_orders = cm_orders[
    (cm_orders["status"] == "DELIVERED") &
    (cm_orders["is_test"] == False) &
    (cm_orders["created_at_ist"] >=
     pd.Timestamp("2026-09-28", tz="Asia/Kolkata")) &
    (cm_orders["created_at_ist"].dt.hour < 4)
].copy()

cm_orders["hour"] = cm_orders["created_at_ist"].dt.hour
cm_orders["night_date"] = cm_orders["created_at_ist"].dt.date

# Rider cost
cm_orders = cm_orders.merge(
    rider,
    on="hour",
    how="left"
)

# Net revenue
cm_orders["net_revenue"] = (
    costs["gross_margin_on_goods"] *
    (cm_orders["gmv"] - cm_orders["discount"])
    + cm_orders["delivery_fee"]
)

# Packaging cost
cm_orders["packaging_cost"] = (
    costs["packaging_cost_per_order"]
)

# Allocate store cost across ALL orders in each store-night
night_stores = stores[
    stores["night_enabled"] == True
]

all_nights = pd.date_range(
    start="2026-09-28",
    end=cm_orders["created_at_ist"].max().date(),
    freq="D"
).date

store_nights = pd.MultiIndex.from_product(
    [night_stores["store_id"], all_nights],
    names=["store_id", "night_date"]
).to_frame(index=False)

store_counts = (
    cm_orders.groupby(["store_id", "night_date"])
    .size()
    .reset_index(name="order_count")
)

store_nights = store_nights.merge(
    store_counts,
    on=["store_id", "night_date"],
    how="left"
)

store_nights["order_count"] = (
    store_nights["order_count"].fillna(0)
)

store_nights["store_cost_per_order"] = (
    costs["night_store_cost_per_store_per_night_inr"] /
    store_nights["order_count"].replace(0, float("nan"))
)

cm_orders = cm_orders.merge(
    store_nights[
        ["store_id", "night_date", "store_cost_per_order"]
    ],
    on=["store_id", "night_date"],
    how="left"
)

# Contribution margin per order
cm_orders["contribution_margin"] = (
    cm_orders["net_revenue"]
    - cm_orders["rider_cost_per_order"]
    - cm_orders["packaging_cost"]
    - cm_orders["store_cost_per_order"]
)

# Attach experiment groups
cm_orders = cm_orders.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# Compare groups
cm_results = (
    cm_orders.groupby("experiment_group")
    .agg(
        total_orders=("order_id", "count"),
        total_contribution_margin=("contribution_margin", "sum"),
        avg_margin_per_order=("contribution_margin", "mean")
    )
    .reset_index()
)

# Include assigned users, even if they made zero orders
cm_results = cm_results.merge(
    experiment.groupby("experiment_group")["customer_id"]
    .nunique()
    .reset_index(name="assigned_users"),
    on="experiment_group"
)

cm_results["margin_per_assigned_user"] = (
    cm_results["total_contribution_margin"] /
    cm_results["assigned_users"]
)

print(cm_results.to_string(index=False))
print("\nZero-order store-nights:",
      (store_nights["order_count"] == 0).sum())

print("Missing rider costs:",
      cm_orders["rider_cost_per_order"].isna().sum())

import numpy as np
from scipy.stats import bootstrap

print("\n========== 95% CONFIDENCE INTERVAL ==========")

control_values = experiment_results.loc[
    experiment_results["experiment_group"] == "control",
    "night_orders"
].to_numpy()

treatment_values = experiment_results.loc[
    experiment_results["experiment_group"] == "free_delivery",
    "night_orders"
].to_numpy()

def mean_difference(x, y):
    return np.mean(x) - np.mean(y)

ci_result = bootstrap(
    (treatment_values, control_values),
    mean_difference,
    n_resamples=5000,
    confidence_level=0.95,
    method="percentile",
    random_state=np.random.default_rng(42)
)

print("Mean Difference:",
      round(treatment_values.mean() - control_values.mean(), 4))

print("95% CI Lower:",
      round(ci_result.confidence_interval.low, 4))

print("95% CI Upper:",
      round(ci_result.confidence_interval.high, 4))

print("\n========== WEEK-WISE EXPERIMENT ANALYSIS ==========")

weekly_data = night_orders.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

weekly_data["week"] = (
    weekly_data["created_at_ist"].dt.to_period("W").astype(str)
)

weekly_users = experiment.copy()

weekly_users["week"] = "All Weeks"

# Count assigned customers in each group
weekly_denominators = (
    weekly_users.groupby("experiment_group")
    ["customer_id"].nunique()
)


weekly_results = (
    weekly_data.groupby(["week", "experiment_group"])
    .agg(total_night_orders=("order_id", "count"))
    .reset_index()
)

print(weekly_results.to_string(index=False))

# Weekly orders per assigned user
weekly_denominators = (
    experiment.groupby("experiment_group")["customer_id"]
    .nunique()
)

weekly_results["assigned_users"] = (
    weekly_results["experiment_group"]
    .map(weekly_denominators)
)

weekly_results["orders_per_user"] = (
    weekly_results["total_night_orders"] /
    weekly_results["assigned_users"]
)

# Calculate weekly lift
weekly_pivot = weekly_results.pivot(
    index="week",
    columns="experiment_group",
    values="orders_per_user"
)

weekly_pivot["lift_percent"] = (
    (weekly_pivot["free_delivery"] -
     weekly_pivot["control"]) /
    weekly_pivot["control"] * 100
)

print("\n========== WEEKLY ORDER FREQUENCY & LIFT ==========")
print(weekly_pivot.round(4).to_string())

from scipy.stats import chi2_contingency

print("\n========== CONVERSION RATE SIGNIFICANCE TEST ==========")

conversion_table = pd.crosstab(
    experiment_results["experiment_group"],
    experiment_results["converted"]
)

print("\nConversion Table:")
print(conversion_table)

chi2, p_value, dof, expected = chi2_contingency(
    conversion_table
)

print("\nChi-square Statistic:", chi2)
print("P-value:", p_value)

if p_value < 0.05:
    print("Result: Conversion difference is statistically significant")
else:
    print("Result: Conversion difference is NOT statistically significant")

    from scipy.stats import mannwhitneyu

print("\n========== AOV SIGNIFICANCE TEST ==========")

control_aov = aov_data.loc[
    aov_data["experiment_group"] == "control",
    "gmv"
]

treatment_aov = aov_data.loc[
    aov_data["experiment_group"] == "free_delivery",
    "gmv"
]

statistic, p_value = mannwhitneyu(
    treatment_aov,
    control_aov,
    alternative="two-sided"
)

print("Control AOV:", round(control_aov.mean(), 2))
print("Free Delivery AOV:", round(treatment_aov.mean(), 2))
print("P-value:", p_value)

if p_value < 0.05:
    print("Result: AOV difference is statistically significant")
else:
    print("Result: AOV difference is NOT statistically significant")

    print("\n========== CONTRIBUTION MARGIN SIGNIFICANCE TEST ==========")

control_cm = cm_orders.loc[
    cm_orders["experiment_group"] == "control",
    "contribution_margin"
]

treatment_cm = cm_orders.loc[
    cm_orders["experiment_group"] == "free_delivery",
    "contribution_margin"
]

statistic, p_value = mannwhitneyu(
    treatment_cm,
    control_cm,
    alternative="two-sided"
)

print("Control Avg Margin:", round(control_cm.mean(), 2))
print("Free Delivery Avg Margin:", round(treatment_cm.mean(), 2))
print("P-value:", p_value)

if p_value < 0.05:
    print("Result: Contribution margin difference is statistically significant")
else:
    print("Result: Contribution margin difference is NOT statistically significant")
print("\n========== CONTRIBUTION MARGIN 95% CI ==========")

control_cm_values = control_cm.to_numpy()
treatment_cm_values = treatment_cm.to_numpy()

cm_ci = bootstrap(
    (treatment_cm_values, control_cm_values),
    mean_difference,
    n_resamples=5000,
    confidence_level=0.95,
    method="percentile",
    random_state=np.random.default_rng(42)
)

print(
    "Mean Margin Difference:",
    round(treatment_cm.mean() - control_cm.mean(), 2)
)

print(
    "95% CI Lower:",
    round(cm_ci.confidence_interval.low, 2)
)

print(
    "95% CI Upper:",
    round(cm_ci.confidence_interval.high, 2)
)

print("\n========== DAY 5 FINAL VALIDATION ==========")

print("Total assigned customers:",
      experiment["customer_id"].nunique())

print("Duplicate assignment IDs:",
      experiment["customer_id"].duplicated().sum())

print("Total night orders:",
      len(night_orders))

print("Experiment group night orders:",
      cm_orders.groupby("experiment_group")["order_id"].count().to_dict())

print("Missing contribution margins:",
      cm_orders["contribution_margin"].isna().sum())

print("Missing rider costs:",
      cm_orders["rider_cost_per_order"].isna().sum())

print("Duplicate experiment customer IDs:",
      experiment_results["customer_id"].duplicated().sum())

print("\nValidation checks:")
print("Unique assignment IDs:",
      experiment["customer_id"].is_unique)

print("No missing contribution margins:",
      cm_orders["contribution_margin"].notna().all())

print("No missing rider costs:",
      cm_orders["rider_cost_per_order"].notna().all())
print("\n========== DAY 5 FINAL VALIDATION ==========")

print("Total assigned customers:",
      experiment["customer_id"].nunique())

print("Duplicate assignment IDs:",
      experiment["customer_id"].duplicated().sum())

print("Total night orders:",
      len(night_orders))

print("Experiment group night orders:",
      cm_orders.groupby("experiment_group")["order_id"].count().to_dict())

print("Missing contribution margins:",
      cm_orders["contribution_margin"].isna().sum())

print("Missing rider costs:",
      cm_orders["rider_cost_per_order"].isna().sum())

print("Duplicate experiment customer IDs:",
      experiment_results["customer_id"].duplicated().sum())

print("\nValidation checks:")
print("Unique assignment IDs:",
      experiment["customer_id"].is_unique)

print("No missing contribution margins:",
      cm_orders["contribution_margin"].notna().all())

print("No missing rider costs:",
      cm_orders["rider_cost_per_order"].notna().all())