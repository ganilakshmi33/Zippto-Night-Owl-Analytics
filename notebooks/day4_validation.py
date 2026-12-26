
import pandas as pd
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
DATA_DIR = os.path.join(BASE_DIR, "data", "processed")

# Load files
df = pd.read_csv(
    os.path.join(DATA_DIR, "cleaned_orders.csv"),
    low_memory=False
)

stores = pd.read_csv(os.path.join(RAW_DIR, "stores.csv"))
rider = pd.read_csv(os.path.join(RAW_DIR, "cost_rider_by_hour.csv"))

with open(os.path.join(RAW_DIR, "cost_sheet.json")) as f:
    costs = json.load(f)

# Prepare orders
df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

orders = df[
    (df["status"] == "DELIVERED") &
    (df["is_test"] == False) &
    (df["created_at_ist"] >= launch_date)
].copy()

orders["hour"] = orders["created_at_ist"].dt.hour
orders["night_date"] = orders["created_at_ist"].dt.date
orders["hour_band"] = orders["hour"].apply(
    lambda x: "Night" if x < 4 else "Day"
)

orders = orders.merge(rider, on="hour", how="left")

orders["net_revenue"] = (
    costs["gross_margin_on_goods"] *
    (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["packaging_cost"] = costs["packaging_cost_per_order"]

# Night store cost
night_stores = stores[stores["night_enabled"] == True]

last_date = orders["created_at_ist"].max().date()

all_nights = pd.date_range(
    start="2026-09-28",
    end=last_date,
    freq="D"
).date

all_store_nights = pd.MultiIndex.from_product(
    [night_stores["store_id"], all_nights],
    names=["store_id", "night_date"]
).to_frame(index=False)

night_orders = orders[orders["hour_band"] == "Night"].copy()

store_counts = night_orders.groupby(
    ["store_id", "night_date"]
).size().reset_index(name="order_count")

all_store_nights = all_store_nights.merge(
    store_counts,
    on=["store_id", "night_date"],
    how="left"
)

all_store_nights["order_count"] = (
    all_store_nights["order_count"].fillna(0)
)

all_store_nights["store_cost"] = costs[
    "night_store_cost_per_store_per_night_inr"
]

# Allocate store cost to orders where orders exist
all_store_nights["store_cost_per_order"] = (
    all_store_nights["store_cost"] /
    all_store_nights["order_count"].replace(0, float("nan"))
)

night_orders = night_orders.merge(
    all_store_nights[
        ["store_id", "night_date", "store_cost_per_order"]
    ],
    on=["store_id", "night_date"],
    how="left"
)

# Contribution margin
night_orders["contribution_margin"] = (
    night_orders["net_revenue"]
    - night_orders["rider_cost_per_order"]
    - night_orders["packaging_cost"]
    - night_orders["store_cost_per_order"]
)

day_orders = orders[orders["hour_band"] == "Day"].copy()

day_orders["contribution_margin"] = (
    day_orders["net_revenue"]
    - day_orders["rider_cost_per_order"]
    - day_orders["packaging_cost"]
)

# Validation
print("\n========== DAY 4 VALIDATION ==========")

print("Total stores:", stores["store_id"].nunique())
print("Night-enabled stores:", len(night_stores))
print("Analysis nights:", len(all_nights))

print("Expected store-nights:",
      len(night_stores) * len(all_nights))
print("Actual store-nights:", len(all_store_nights))
print("Zero-order store-nights:",
      (all_store_nights["order_count"] == 0).sum())

print("\nNight orders:", len(night_orders))
print("Day orders:", len(day_orders))

print("Missing rider costs:",
      orders["rider_cost_per_order"].isna().sum())

print("\nNight average margin:",
      round(night_orders["contribution_margin"].mean(), 2))
print("Day average margin:",
      round(day_orders["contribution_margin"].mean(), 2))

print("\nNight total margin:",
      round(night_orders["contribution_margin"].sum(), 2))
print("Day total margin:",
      round(day_orders["contribution_margin"].sum(), 2))

print("\n========== VALIDATION STATUS ==========")
print("Store-night count correct:",
      len(all_store_nights) == len(night_stores) * len(all_nights))
print("Missing rider costs:",
      orders["rider_cost_per_order"].isna().sum())
