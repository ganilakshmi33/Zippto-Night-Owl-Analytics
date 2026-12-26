import pandas as pd
import json
import os

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

RAW_DIR = os.path.join(BASE_DIR, "data", "raw")

# 1. Read cost sheet
cost_file = os.path.join(RAW_DIR, "cost_sheet.json")

with open(cost_file, "r") as file:
    cost_data = json.load(file)

print("========== COST SHEET ==========")
print(json.dumps(cost_data, indent=4))


# 2. Read rider cost by hour
rider_file = os.path.join(
    RAW_DIR,
    "cost_rider_by_hour.csv"
)

rider_cost = pd.read_csv(rider_file)

print("\n========== RIDER COST DATA ==========")
print(rider_cost.head(10))

print("\n========== COLUMNS ==========")
print(rider_cost.columns.tolist())

print("\n========== DATA TYPES ==========")
print(rider_cost.dtypes)

print("\n========== MISSING VALUES ==========")
print(rider_cost.isnull().sum())

# 3. Inspect stores data

stores_file = os.path.join(
    RAW_DIR,
    "stores.csv"
)

stores = pd.read_csv(stores_file)

print("\n========== STORES DATA ==========")

print(stores.head(10))

print("\n========== STORE COLUMNS ==========")
print(stores.columns.tolist())

print("\n========== STORE DATA TYPES ==========")
print(stores.dtypes)

print("\n========== MISSING VALUES ==========")
print(stores.isnull().sum())

print("\n========== UNIQUE STORE COUNT ==========")
print(stores["store_id"].nunique())

night_stores = stores[stores["night_enabled"] == True]

print("Total stores:", len(stores))
print("Night-enabled stores:", len(night_stores))
print(night_stores.groupby("city").size())

night_orders = pd.read_csv(
    os.path.join(BASE_DIR, "data", "processed", "cleaned_orders.csv"),
    low_memory=False
)

night_orders["created_at_ist"] = pd.to_datetime(
    night_orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

night_orders = night_orders[
    (night_orders["created_at_ist"] >= "2026-09-28 00:00:00+05:30") &
    (night_orders["created_at_ist"].dt.hour < 4) &
    (night_orders["status"] == "DELIVERED") &
    (night_orders["is_test"] == False)
]

print("Night order dates:", night_orders["created_at_ist"].dt.date.nunique())

night_orders["net_revenue"] = (
    0.22 * (night_orders["gmv"] - night_orders["discount"])
    + night_orders["delivery_fee"]
)

print(night_orders[
    ["gmv", "discount", "delivery_fee", "net_revenue"]
].head())

night_orders["hour"] = night_orders["created_at_ist"].dt.hour

night_orders = night_orders.merge(
    rider_cost,
    on="hour",
    how="left"
)

print(night_orders[
    ["hour", "rider_cost_per_order"]
].head())

print("Missing rider costs:",
      night_orders["rider_cost_per_order"].isna().sum())

night_orders["packaging_cost"] = 7

print(night_orders[
    ["order_id", "packaging_cost"]
].head())

night_orders["night_date"] = (
    night_orders["created_at_ist"].dt.date
)

store_night_orders = night_orders.groupby(
    ["store_id", "night_date"]
).size().reset_index(name="order_count")

print(store_night_orders.head())
print("Store-night records:", len(store_night_orders))

all_nights = pd.date_range(
    start="2026-09-28",
    end=night_orders["night_date"].max(),
    freq="D"
).date

all_store_nights = pd.MultiIndex.from_product(
    [night_stores["store_id"], all_nights],
    names=["store_id", "night_date"]
).to_frame(index=False)

all_store_nights = all_store_nights.merge(
    store_night_orders,
    on=["store_id", "night_date"],
    how="left"
)

all_store_nights["order_count"] = (
    all_store_nights["order_count"].fillna(0)
)

print("Total store-nights:", len(all_store_nights))
print("Zero-order store-nights:",
      (all_store_nights["order_count"] == 0).sum())

all_store_nights["store_cost"] = 2300

all_store_nights["store_cost_per_order"] = (
    all_store_nights["store_cost"] /
    all_store_nights["order_count"].replace(0, float("nan"))
)

print(all_store_nights.head())

night_orders = night_orders.merge(
    all_store_nights[
        ["store_id", "night_date", "store_cost_per_order"]
    ],
    on=["store_id", "night_date"],
    how="left"
)

night_orders["contribution_margin"] = (
    night_orders["net_revenue"]
    - night_orders["rider_cost_per_order"]
    - night_orders["packaging_cost"]
    - night_orders["store_cost_per_order"]
)

print(night_orders[
    ["net_revenue", "rider_cost_per_order",
     "packaging_cost", "store_cost_per_order",
     "contribution_margin"]
].head())

day_orders = pd.read_csv(
    os.path.join(BASE_DIR, "data", "processed", "cleaned_orders.csv"),
    low_memory=False
)

day_orders["created_at_ist"] = pd.to_datetime(
    day_orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

day_orders = day_orders[
    (day_orders["created_at_ist"] >= "2026-09-28 00:00:00+05:30") &
    (day_orders["created_at_ist"].dt.hour >= 4) &
    (day_orders["status"] == "DELIVERED") &
    (day_orders["is_test"] == False)
].copy()

day_orders["hour"] = day_orders["created_at_ist"].dt.hour

day_orders = day_orders.merge(
    rider_cost, on="hour", how="left"
)

day_orders["net_revenue"] = (
    0.22 * (day_orders["gmv"] - day_orders["discount"])
    + day_orders["delivery_fee"]
)

day_orders["packaging_cost"] = 7
day_orders["store_cost_per_order"] = 0

day_orders["contribution_margin"] = (
    day_orders["net_revenue"]
    - day_orders["rider_cost_per_order"]
    - day_orders["packaging_cost"]
)

print("\n========== DAY CONTRIBUTION MARGIN ==========")
print(day_orders["contribution_margin"].describe())

print("\n========== NIGHT CONTRIBUTION MARGIN ==========")

print(night_orders["contribution_margin"].describe())

city_night_margin = night_orders.groupby("city_normalized").agg(
    total_orders=("order_id", "count"),
    total_margin=("contribution_margin", "sum"),
    avg_margin_per_order=("contribution_margin", "mean")
)

print("\n========== CITY-WISE NIGHT MARGIN ==========")
print(city_night_margin.round(2).sort_values(
    "avg_margin_per_order"
).to_string())

print("\n========== UNIT ECONOMICS VALIDATION ==========")

print("Night orders:", len(night_orders))
print("Day orders:", len(day_orders))

print("Night total margin:",
      round(night_orders["contribution_margin"].sum(), 2))

print("Day total margin:",
      round(day_orders["contribution_margin"].sum(), 2))

print("Night average margin:",
      round(night_orders["contribution_margin"].mean(), 2))

print("Day average margin:",
      round(day_orders["contribution_margin"].mean(), 2))

print("Expected store-nights:", 16 * 56)
print("Actual store-nights:", len(all_store_nights))
print("Zero-order store-nights:",
      (all_store_nights["order_count"] == 0).sum())