import runpy
import streamlit as st
import pandas as pd

import os
import zipfile
import urllib.request

st.set_page_config(
    page_title="Zippto Business Dashboard",
    page_icon="🛒",
    layout="wide"
)

LAUNCH_DATE = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
NIGHT_STORE_COST = 2300
PACKAGING_COST = 7
GROSS_MARGIN_RATE = 0.22

DATA_URL = "https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip"
DATA_DIR = "data"

DATA_URL = "https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip"

def download_data():
    raw_dir = "data/raw"
    processed_dir = "data/processed"

    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(processed_dir, exist_ok=True)

    required_files = [
        "orders.csv",
        "experiment_assignment.csv",
        "cost_rider_by_hour.csv",
        "stores.csv",
        "cost_sheet.json"
    ]

    if not all(
        os.path.exists(os.path.join(raw_dir, f))
        for f in required_files
    ):
        zip_path = "data/dataset.zip"
        urllib.request.urlretrieve(DATA_URL, zip_path)

        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(raw_dir)

        os.remove(zip_path)

@st.cache_data
def load_data():

    cleaned_file = "data/processed/cleaned_orders.csv"

    if not os.path.exists(cleaned_file):
        os.makedirs("data/processed", exist_ok=True)

        runpy.run_path("notebooks/timestamp_cleaning.py")

    df = pd.read_csv(
        cleaned_file,
        low_memory=False
    )

    exp = pd.read_csv("data/raw/experiment_assignment.csv")
    rider = pd.read_csv("data/raw/cost_rider_by_hour.csv")
    stores = pd.read_csv("data/raw/stores.csv")

    return df, exp, rider, stores


download_data()

df, experiment_df, rider_cost_df, stores_df = load_data()
orders = df[
    (df["status"] == "DELIVERED") &
    (~df["is_test"]) &
    (~df["is_refund"])
].copy()

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], errors="coerce"
)

if orders["created_at_ist"].dt.tz is None:
    orders["created_at_ist"] = (
        orders["created_at_ist"].dt.tz_localize("Asia/Kolkata")
    )

orders = orders[
    orders["created_at_ist"] >= LAUNCH_DATE
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour
orders["order_date"] = orders["created_at_ist"].dt.date

orders["hour_band"] = orders["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

orders["week_number"] = (
    (orders["created_at_ist"] - LAUNCH_DATE).dt.days // 7
) + 1

orders = orders.merge(
    rider_cost_df,
    on="hour",
    how="left",
    validate="many_to_one"
)

orders = orders.merge(
    experiment_df[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

# Allocate night store cost across night-enabled stores only
stores_df["night_enabled"] = (
    stores_df["night_enabled"]
    .astype(str)
    .str.strip()
    .str.lower()
    .eq("true")
)

night_store_ids = stores_df.loc[
    stores_df["night_enabled"],
    "store_id"
].unique()

night_orders = orders[
    (orders["hour_band"] == "Night") &
    (orders["store_id"].isin(night_store_ids))
].copy()

store_night_counts = (
    night_orders
    .groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="night_order_count")
)

orders = orders.merge(
    store_night_counts,
    on=["store_id", "order_date"],
    how="left",
    validate="many_to_one"
)

night_mask = (
    (orders["hour_band"] == "Night") &
    (orders["store_id"].isin(night_store_ids))
)

orders["store_cost_allocated"] = (
    (NIGHT_STORE_COST / orders["night_order_count"])
    .where(night_mask, 0.0)
    .fillna(0.0)
)

orders.drop(columns=["night_order_count"], inplace=True)
orders["net_revenue"] = (
    GROSS_MARGIN_RATE * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["contribution_margin"] = (
    orders["net_revenue"]
    - orders["rider_cost_per_order"]
    - PACKAGING_COST
    - orders["store_cost_allocated"]
)

# Filters
st.title("🛒 Zippto Business Dashboard")
st.write("Night Owl Data Analysis")
st.caption("Analysis period: 28 September 2026 onwards")

st.sidebar.header("Dashboard Filters")

city_options = ["All Cities"] + sorted(
    orders["city_normalized"].dropna().unique().tolist()
)
selected_city = st.sidebar.selectbox("Select City", city_options)

selected_band = st.sidebar.selectbox(
    "Select Hour Band", ["All", "Night", "Day"]
)

week_options = ["All Weeks"] + sorted(
    orders["week_number"].dropna().unique().tolist()
)
selected_week = st.sidebar.selectbox("Select Week", week_options)

selected_experiment = st.sidebar.selectbox(
    "Select Experiment Group",
    ["All", "Control", "Free Delivery"]
)

filtered_orders = orders.copy()

if selected_city != "All Cities":
    filtered_orders = filtered_orders[
        filtered_orders["city_normalized"] == selected_city
    ]

if selected_band != "All":
    filtered_orders = filtered_orders[
        filtered_orders["hour_band"] == selected_band
    ]

if selected_week != "All Weeks":
    filtered_orders = filtered_orders[
        filtered_orders["week_number"] == selected_week
    ]

if selected_experiment == "Control":
    filtered_orders = filtered_orders[
        filtered_orders["experiment_group"] == "control"
    ]
elif selected_experiment == "Free Delivery":
    filtered_orders = filtered_orders[
        filtered_orders["experiment_group"] == "free_delivery"
    ]

# Business overview
total_orders = len(filtered_orders)
total_gmv = filtered_orders["gmv"].sum()
aov = total_gmv / total_orders if total_orders else 0

st.subheader("Business Overview")
col1, col2, col3 = st.columns(3)

col1.metric("Delivered Orders", f"{total_orders:,}")
col2.metric("Gross GMV", f"₹{total_gmv:,.2f}")
col3.metric("Average Order Value", f"₹{aov:,.2f}")

# Charts
st.subheader("Order Analysis")
col1, col2 = st.columns(2)

with col1:
    st.write("City-wise Orders")
    st.bar_chart(
        filtered_orders.groupby("city_normalized").size()
    )

with col2:
    st.write("Night vs Day Orders")
    st.bar_chart(
        filtered_orders.groupby("hour_band").size()
    )

# Customer and delivery metrics
st.subheader("Customer & Delivery Metrics")

if total_orders > 0:
    valid_delivery = filtered_orders.dropna(
        subset=["delivered_minutes", "promised_minutes"]
    )

    on_time_percentage = (
        (
            valid_delivery["delivered_minutes"]
            <= valid_delivery["promised_minutes"]
        ).mean() * 100
        if len(valid_delivery) else 0
    )

    customer_counts = (
        filtered_orders.groupby("customer_id")["order_id"].nunique()
    )

    repeat_rate = (
        (customer_counts > 1).mean() * 100
        if len(customer_counts) else 0
    )

    cm_per_order = filtered_orders["contribution_margin"].mean()

else:
    on_time_percentage = 0
    repeat_rate = 0
    cm_per_order = 0

metric1, metric2, metric3 = st.columns(3)
metric1.metric("On-Time Delivery", f"{on_time_percentage:.2f}%")
metric2.metric("Repeat Rate", f"{repeat_rate:.2f}%")
metric3.metric("Contribution Margin / Order", f"₹{cm_per_order:,.2f}")

# Cost overview
st.subheader("Cost Overview")

total_rider_cost = filtered_orders["rider_cost_per_order"].sum()
total_packaging_cost = total_orders * PACKAGING_COST
allocated_store_cost = filtered_orders["store_cost_allocated"].sum()

cost1, cost2, cost3 = st.columns(3)
cost1.metric("Rider Cost", f"₹{total_rider_cost:,.2f}")
cost2.metric("Packaging Cost", f"₹{total_packaging_cost:,.2f}")
cost3.metric("Allocated Night Store Cost", f"₹{allocated_store_cost:,.2f}")

st.caption(
    "Store cost is allocated across night orders at store-date level. "
    "Zero-order store-night costs are not included in this order-level "
    "allocation and must be added separately to total business contribution."
)

st.subheader("Data Validation")
st.write("Missing rider costs:", int(orders["rider_cost_per_order"].isna().sum()))
st.write("Missing experiment assignments:", int(orders["experiment_group"].isna().sum()))
st.write("Orders in current filter:", total_orders)


# ==========================================
# 20. ORDER LEVEL DRILLDOWN
# ==========================================

st.subheader("Order-Level Drilldown")

drilldown_columns = [
    "order_id",
    "customer_id",
    "city_normalized",
    "created_at_ist",
    "hour_band",
    "gmv",
    "discount",
    "delivery_fee",
    "rider_cost_per_order",
    "store_cost_allocated",
    "contribution_margin"
]

drilldown_df = filtered_orders[drilldown_columns].copy()

st.dataframe(
    drilldown_df,
    use_container_width=True,
    hide_index=True
)

st.caption(
    f"Showing {len(drilldown_df):,} orders based on selected filters."
)

