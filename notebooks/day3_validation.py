
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

df = pd.read_csv(
    os.path.join(BASE_DIR, "data", "processed", "cleaned_orders.csv"),
    low_memory=False
)

df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

# Delivered non-test orders
delivered = df[
    (df["status"] == "DELIVERED") &
    (df["is_test"] == False)
].copy()

delivered["hour"] = delivered["created_at_ist"].dt.hour

delivered["hour_band"] = delivered["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

since_launch = delivered[
    delivered["created_at_ist"] >= launch_date
].copy()

night = since_launch[since_launch["hour_band"] == "Night"]
day = since_launch[since_launch["hour_band"] == "Day"]

print("\n========== DAY 3 VALIDATION ==========")

# Q1
print("\nQ1 - Total delivered orders:", len(delivered))

# Q3
print("\nQ3 - Night order share:",
      round(len(night) / len(since_launch) * 100, 2), "%")

# Q4
print("\nQ4 - AOV")
print("Night:", round(night["gmv"].mean(), 2))
print("Day:", round(day["gmv"].mean(), 2))

# Q5
print("\nQ5 - On-time delivery")

for name, group in [("Night", night), ("Day", day)]:
    on_time = (
        group["delivered_minutes"] <= group["promised_minutes"]
    )
    print(name, round(on_time.mean() * 100, 2), "%")

# Q8
night_customer_orders = night.groupby("customer_id").size()

repeat_rate = (
    (night_customer_orders >= 2).sum()
    / len(night_customer_orders) * 100
)

print("\nQ8 - Night repeat rate:", round(repeat_rate, 2), "%")

# Data quality checks
print("\n========== DATA QUALITY ==========")
print("Duplicate order IDs:", df["order_id"].duplicated().sum())
print("Missing order IDs:", df["order_id"].isna().sum())
print("Missing city values:", df["city_normalized"].isna().sum())
print("Unique cities:", df["city_normalized"].nunique())

print("\n========== FINAL CHECK ==========")
print("Since-launch orders:", len(since_launch))
print("Night + Day orders:", len(night) + len(day))
print("Order count matches:",
      len(since_launch) == len(night) + len(day))
