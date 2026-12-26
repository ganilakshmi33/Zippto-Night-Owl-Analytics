from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

EXPECTED = {
    "all_orders": 173726,
    "all_gmv": 97003805.44,
    "all_aov": 558.37,
    "all_on_time": 68.90,
    "all_repeat": 84.40,
    "all_cm": 77.13,
    "night_orders": 29343,
    "night_aov": 475.08,
    "night_on_time": 80.31,
    "night_repeat": 85.72,
    "night_cm": -21.52,
    "night_rider_cost": 1701894,
    "night_packaging_cost": 205401,
    "night_store_cost": 2060800,
    "hyderabad_night_orders": 5061,
}

passed = 0
failed = 0

def check(name, actual, expected, tolerance=0):
    global passed, failed

    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        result = abs(actual - expected) <= tolerance
    else:
        result = actual == expected

    if result:
        passed += 1
        print(f"PASS | {name} | Actual: {actual}")
    else:
        failed += 1
        print(
            f"FAIL | {name} | Actual: {actual} "
            f"| Expected: {expected}"
        )

def section(title):
    print("\n" + "=" * 55)
    print(title)
    print("=" * 55)

def repeat_rate(data):
    counts = data.groupby("customer_id")["order_id"].nunique()
    return (counts > 1).mean() * 100 if len(counts) else 0

def on_time_rate(data):
    valid = data.dropna(
        subset=["delivered_minutes", "promised_minutes"]
    )
    if valid.empty:
        return 0
    return (
        valid["delivered_minutes"] <= valid["promised_minutes"]
    ).mean() * 100

def metrics(data):
    return {
        "orders": len(data),
        "gmv": data["gmv"].sum(),
        "aov": data["gmv"].mean() if len(data) else 0,
        "on_time": on_time_rate(data),
        "repeat": repeat_rate(data),
        "cm": data["contribution_margin"].mean() if len(data) else 0,
        "rider": data["rider_cost_per_order"].sum(),
        "packaging": len(data) * 7,
        "store": data["store_cost_allocated"].sum(),
    }

section("DAY 6 - AUTOMATED DASHBOARD VALIDATION")

# 1. Load source files
orders = pd.read_csv(
    DATA / "processed" / "cleaned_orders.csv",
    low_memory=False
)
experiment = pd.read_csv(DATA / "raw" / "experiment_assignment.csv")
rider = pd.read_csv(DATA / "raw" / "cost_rider_by_hour.csv")
stores = pd.read_csv(DATA / "raw" / "stores.csv")

print("Source files loaded successfully.")

# 2. Check required columns
required_orders = {
    "order_id", "customer_id", "store_id", "status",
    "is_test", "is_refund", "created_at_ist",
    "gmv", "discount", "delivery_fee",
    "delivered_minutes", "promised_minutes",
    "city_normalized"
}
required_experiment = {"customer_id", "experiment_group"}
required_rider = {"hour", "rider_cost_per_order"}
required_stores = {"store_id", "night_enabled"}

check("Required order columns present",
      required_orders.issubset(orders.columns), True)
check("Required experiment columns present",
      required_experiment.issubset(experiment.columns), True)
check("Required rider columns present",
      required_rider.issubset(rider.columns), True)
check("Required store columns present",
      required_stores.issubset(stores.columns), True)

if failed:
    raise SystemExit("Required columns missing. Fix the source data first.")

# 3. Rebuild dashboard dataset using app.py logic
launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

data = orders[
    (orders["status"] == "DELIVERED") &
    (~orders["is_test"]) &
    (~orders["is_refund"])
].copy()

data["created_at_ist"] = pd.to_datetime(
    data["created_at_ist"], errors="coerce"
)

if data["created_at_ist"].dt.tz is None:
    data["created_at_ist"] = data["created_at_ist"].dt.tz_localize(
        "Asia/Kolkata"
    )

data = data[data["created_at_ist"] >= launch_date].copy()

data["hour"] = data["created_at_ist"].dt.hour
data["order_date"] = data["created_at_ist"].dt.date
data["hour_band"] = data["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

data["week_number"] = (
    (data["created_at_ist"] - launch_date).dt.days // 7
) + 1

data = data.merge(
    rider, on="hour", how="left", validate="many_to_one"
)

data = data.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id", how="left", validate="many_to_one"
)

stores["night_enabled"] = (
    stores["night_enabled"].astype(str).str.strip().str.lower()
    .eq("true")
)

night_store_ids = stores.loc[
    stores["night_enabled"], "store_id"
].unique()

night_orders = data[
    (data["hour_band"] == "Night") &
    (data["store_id"].isin(night_store_ids))
].copy()

store_counts = (
    night_orders.groupby(["store_id", "order_date"])
    .size().reset_index(name="night_order_count")
)

data = data.merge(
    store_counts,
    on=["store_id", "order_date"],
    how="left",
    validate="many_to_one"
)

night_mask = (
    (data["hour_band"] == "Night") &
    (data["store_id"].isin(night_store_ids))
)

data["store_cost_allocated"] = (
    (2300 / data["night_order_count"])
    .where(night_mask, 0.0)
    .fillna(0.0)
)

data["net_revenue"] = (
    0.22 * (data["gmv"] - data["discount"])
    + data["delivery_fee"]
)

data["contribution_margin"] = (
    data["net_revenue"]
    - data["rider_cost_per_order"]
    - 7
    - data["store_cost_allocated"]
)

# 4. Data integrity
section("DATA INTEGRITY")

check("No duplicate order IDs", data["order_id"].is_unique, True)
check("No missing order IDs", data["order_id"].notna().all(), True)
check("No missing customer IDs", data["customer_id"].notna().all(), True)
check("No missing rider costs", data["rider_cost_per_order"].isna().sum(), 0)
check("No missing experiment assignments",
      data["experiment_group"].isna().sum(), 0)

# 5. All Hours dashboard metrics
section("ALL HOURS DASHBOARD")

all_metrics = metrics(data)

check("All Hours orders", all_metrics["orders"],
      EXPECTED["all_orders"])
check("All Hours Gross GMV", all_metrics["gmv"],
      EXPECTED["all_gmv"], 1)
check("All Hours AOV", all_metrics["aov"],
      EXPECTED["all_aov"], 0.01)
check("All Hours on-time rate", all_metrics["on_time"],
      EXPECTED["all_on_time"], 0.01)
check("All Hours repeat rate", all_metrics["repeat"],
      EXPECTED["all_repeat"], 0.01)
check("All Hours CM/order", all_metrics["cm"],
      EXPECTED["all_cm"], 0.01)

# 6. Night dashboard metrics
section("NIGHT DASHBOARD")

night = data[data["hour_band"] == "Night"].copy()
night_metrics = metrics(night)

check("Night orders", night_metrics["orders"],
      EXPECTED["night_orders"])
check("Night AOV", night_metrics["aov"],
      EXPECTED["night_aov"], 0.01)
check("Night on-time rate", night_metrics["on_time"],
      EXPECTED["night_on_time"], 0.01)
check("Night repeat rate", night_metrics["repeat"],
      EXPECTED["night_repeat"], 0.01)
check("Night CM/order", night_metrics["cm"],
      EXPECTED["night_cm"], 0.01)
check("Night rider cost", night_metrics["rider"],
      EXPECTED["night_rider_cost"], 1)
check("Night packaging cost", night_metrics["packaging"],
      EXPECTED["night_packaging_cost"])
check("Night allocated store cost", night_metrics["store"],
      EXPECTED["night_store_cost"], 1)

# 7. Day vs Night reconciliation
section("DAY VS NIGHT RECONCILIATION")

day = data[data["hour_band"] == "Day"].copy()
day_metrics = metrics(day)

check("Day + Night orders equal All Hours",
      day_metrics["orders"] + night_metrics["orders"],
      all_metrics["orders"])
check("Day + Night GMV equal All Hours",
      day_metrics["gmv"] + night_metrics["gmv"],
      all_metrics["gmv"], 0.01)

# 8. City filter
section("CITY FILTER VALIDATION")

hyderabad_night = night[
    night["city_normalized"] == "Hyderabad"
]

check("Hyderabad Night orders",
      len(hyderabad_night),
      EXPECTED["hyderabad_night_orders"])

# 9. Final result
section("FINAL VALIDATION SUMMARY")

print("Passed:", passed)
print("Failed:", failed)

if failed == 0:
    print("\nRESULT: ALL CHECKS PASSED")
else:
    print("\nRESULT: VALIDATION FAILED - REVIEW FAILURES")

raise SystemExit(0 if failed == 0 else 1)
