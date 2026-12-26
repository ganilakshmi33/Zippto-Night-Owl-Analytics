
import pandas as pd

# Load cleaned dataset

df = pd.read_csv(
    "data/processed/cleaned_orders.csv",
    dtype={"promo_code": "string"},
    low_memory=False
)

# Basic dataset overview
print("========== EDA OVERVIEW ==========")

print("\nDataset Shape:")
print(df.shape)

print("\nFirst 5 Records:")
print(df.head())

print("\nColumn Information:")
print(df.info())

print("\nStatistical Summary:")
print(df.describe())


# Order Status Analysis

print("\n========== ORDER STATUS ANALYSIS ==========")

print(df["status"].value_counts())

# City-wise Order Analysis

print("\n========== CITY-WISE ORDER ANALYSIS ==========")

print(df["city_normalized"].value_counts())

# City-wise Order Percentage

print("\n========== CITY-WISE ORDER PERCENTAGE ==========")

print(
    (df["city_normalized"].value_counts(normalize=True) * 100)
    .round(2)
)


# City-wise Order Status Analysis

print("\n========== CITY-WISE STATUS ANALYSIS ==========")

city_status = df.groupby(
    ["city_normalized", "status"]
).size().unstack(fill_value=0)

print(city_status)

# City-wise Status Percentage

print("\n========== CITY-WISE STATUS PERCENTAGE ==========")

city_status_percentage = (
    city_status.div(city_status.sum(axis=1), axis=0) * 100
).round(2)

print(city_status_percentage)

# City-wise Delivery Performance

print("\n========== DELIVERY PERFORMANCE ==========")

delivered_df = df[
    df["status"] == "DELIVERED"
].copy()

city_delivery = delivered_df.groupby(
    "city_normalized"
).agg(
    total_deliveries=("order_id", "count"),
    avg_promised_minutes=("promised_minutes", "mean"),
    avg_delivered_minutes=("delivered_minutes", "mean")
).round(2)

print(city_delivery)

# On-time Delivery Percentage

delivered_df["on_time"] = (
    delivered_df["delivered_minutes"]
    <= delivered_df["promised_minutes"]
)

on_time_percentage = (
    delivered_df.groupby("city_normalized")["on_time"]
    .mean() * 100
).round(2)

print("\n========== ON-TIME DELIVERY PERCENTAGE ==========")
print(on_time_percentage)

# Monthly Order Trend Analysis

df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"],
    utc=True
)

df["order_month"] = (
    df["created_at_ist"]
    .dt.tz_convert("Asia/Kolkata")
    .dt.to_period("M")
    .astype(str)
)

monthly_orders = df.groupby(
    "order_month"
).size()

print("\n========== MONTHLY ORDER TREND ==========")
print(monthly_orders)

# Monthly GMV Analysis

print("\n========== MONTHLY GMV ANALYSIS ==========")

sales_df = df[
    df["status"].isin(["DELIVERED", "REFUNDED"])
].copy()

monthly_gmv = sales_df.groupby("order_month").agg(
    total_records=("order_id", "count"),
    total_gmv=("gmv", "sum")
).round(2)

print(monthly_gmv)

# Monthly Average Order Value Analysis

print("\n========== MONTHLY AOV ANALYSIS ==========")

monthly_aov = sales_df.groupby("order_month").agg(
    total_gmv=("gmv", "sum"),
    total_records=("order_id", "count")
)

monthly_aov["average_order_value"] = (
    monthly_aov["total_gmv"] /
    monthly_aov["total_records"]
).round(2)

print(monthly_aov)

# Customer Analysis


# Customer Analysis - Excluding Test Orders

print("\n========== CUSTOMER ANALYSIS ==========")

real_delivered = df[
    (df["status"] == "DELIVERED") &
    (df["is_test"] == False)
].copy()

customer_orders = real_delivered.groupby("customer_id").agg(
    total_orders=("order_id", "count"),
    total_spending=("gmv", "sum")
)

print("\nTop 10 Customers by Spending:")
print(
    customer_orders.sort_values(
        "total_spending", ascending=False
    ).head(10)
)

print("\nTop 10 Customers by Orders:")
print(
    customer_orders.sort_values(
        "total_orders", ascending=False
    ).head(10)
)

print("\nCustomer Summary:")
print("Total customers:", len(customer_orders))

print(
    "Repeat customers:",
    (customer_orders["total_orders"] > 1).sum()
)

# Discount Analysis

print("\n========== DISCOUNT ANALYSIS ==========")

real_orders = df[
    (df["status"] == "DELIVERED") &
    (df["is_test"] == False)
].copy()

discount_summary = real_orders.groupby(
    real_orders["discount"] > 0
).agg(
    total_orders=("order_id", "count"),
    average_gmv=("gmv", "mean"),
    average_discount=("discount", "mean"),
    total_discount=("discount", "sum")
)

discount_summary.index = [
    "No Discount",
    "Discount Applied"
]
print(discount_summary.round(2).to_string())

# Hourly Order Analysis

print("\n========== HOURLY ORDER ANALYSIS ==========")

real_delivered["created_at_ist"] = pd.to_datetime(
    real_delivered["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

real_delivered["order_hour"] = (
    real_delivered["created_at_ist"].dt.hour
)

hourly_orders = real_delivered.groupby(
    "order_hour"
).size()

print("\nOrders by Hour:")
print(hourly_orders.to_string())


# Night vs Day Analysis

print("\n========== NIGHT VS DAY ANALYSIS ==========")

real_delivered["hour_band"] = real_delivered[
    "order_hour"
].apply(
    lambda hour: "Night" if 0 <= hour < 4 else "Day"
)

night_day_summary = real_delivered.groupby(
    "hour_band"
).agg(
    total_orders=("order_id", "count"),
    average_gmv=("gmv", "mean"),
    total_gmv=("gmv", "sum")
)

print(night_day_summary.round(2).to_string())

# Since Launch: Night vs Day Analysis

print("\n========== SINCE LAUNCH ANALYSIS ==========")

launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

since_launch = real_delivered[
    real_delivered["created_at_ist"] >= launch_date
].copy()

launch_summary = since_launch.groupby(
    "hour_band"
).agg(
    total_orders=("order_id", "count"),
    average_gmv=("gmv", "mean"),
    total_gmv=("gmv", "sum")
)

print("Launch date:", launch_date)
print("Total delivered orders since launch:", len(since_launch))
print(launch_summary.round(2).to_string())


# Official Q4: AOV - Night vs Day Since Launch

print("\n========== AOV SINCE LAUNCH ==========")

aov_summary = since_launch.groupby("hour_band").agg(
    total_orders=("order_id", "count"),
    total_gmv=("gmv", "sum")
)

aov_summary["AOV"] = (
    aov_summary["total_gmv"] /
    aov_summary["total_orders"]
)

print(aov_summary.round(2).to_string())

# Official Q5: On-Time Delivery Since Launch

print("\n========== ON-TIME DELIVERY SINCE LAUNCH ==========")

since_launch["on_time"] = (
    since_launch["delivered_minutes"] <=
    since_launch["promised_minutes"]
)

on_time_summary = since_launch.groupby("hour_band").agg(
    total_orders=("order_id", "count"),
    on_time_orders=("on_time", "sum")
)

on_time_summary["on_time_percentage"] = (
    on_time_summary["on_time_orders"] /
    on_time_summary["total_orders"] * 100
)

print(on_time_summary.round(2).to_string())

# Official Q8: Night Repeat Rate Since Launch

print("\n========== NIGHT REPEAT RATE SINCE LAUNCH ==========")

night_orders = since_launch[
    since_launch["hour_band"] == "Night"
].copy()

night_customer_orders = night_orders.groupby(
    "customer_id"
).size()

total_night_customers = len(night_customer_orders)

repeat_night_customers = (
    night_customer_orders >= 2
).sum()

night_repeat_rate = (
    repeat_night_customers /
    total_night_customers * 100
)

print("Customers with 1+ Night order:", total_night_customers)
print("Customers with 2+ Night orders:", repeat_night_customers)
print("Night Repeat Rate:", round(night_repeat_rate, 2), "%")

# Official Q9: Refund Rate Since Launch

print("\n========== REFUND RATE SINCE LAUNCH ==========")

refund_data = df[
    (df["is_test"] == False) &
    (df["status"].isin(["DELIVERED", "REFUNDED"])) &
    (df["created_at_ist"].notna())
].copy()

refund_data["created_at_ist"] = pd.to_datetime(
    refund_data["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

refund_data = refund_data[
    refund_data["created_at_ist"] >= launch_date
].copy()

refund_data["hour"] = refund_data["created_at_ist"].dt.hour

refund_data["hour_band"] = refund_data["hour"].apply(
    lambda hour: "Night" if 0 <= hour < 4 else "Day"
)

refund_summary = refund_data.groupby("hour_band").agg(
    total_gmv=("gmv", lambda x: x[x > 0].sum()),
    refunded_gmv=("gmv", lambda x: -x[x < 0].sum())
)

refund_summary["refund_rate_percentage"] = (
    refund_summary["refunded_gmv"] /
    refund_summary["total_gmv"] * 100
)

print(refund_summary.round(2).to_string())

# Official Q2: City-wise Net GMV Since Launch

print("\n========== CITY-WISE NET GMV SINCE LAUNCH ==========")

# Original delivered orders (exclude test orders)
original_orders = df[
    (df["status"] == "DELIVERED") &
    (df["is_test"] == False)
].copy()

original_orders["created_at_ist"] = pd.to_datetime(
    original_orders["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

# Keep orders placed on or after launch date
original_orders = original_orders[
    original_orders["created_at_ist"] >= launch_date
].copy()

# Refund records
refund_orders = df[
    (df["status"] == "REFUNDED") &
    (df["is_test"] == False)
].copy()

# Link each refund to its original order
refund_orders["original_order_id"] = (
    refund_orders["order_id"].str.replace(
        r"-R$", "", regex=True
    )
)



original_lookup = original_orders[
    ["order_id", "city_normalized"]
].copy()

original_lookup = original_lookup.rename(
    columns={"order_id": "original_order_id"}
)

linked_refunds = refund_orders.merge(
    original_lookup,
    on="original_order_id",
    how="inner",
    suffixes=("_refund", "_original")
)

print("\nRefund merge columns:")
print(linked_refunds.columns.tolist())

print("\nRefund DataFrame columns:")
print(refund_orders.columns.tolist())

print("\nLinked Refunds columns:")
print(linked_refunds.columns.tolist())
# Aggregate original GMV by city
city_gmv = original_orders.groupby(
    "city_normalized"
).agg(
    delivered_gmv=("gmv", "sum"),
    delivered_orders=("order_id", "count")
)

# Aggregate refund GMV by original order's city

city_refunds = linked_refunds.groupby(
    "city_normalized_original"
).agg(
    refunded_gmv=("gmv", lambda x: -x.sum()),
    refund_records=("order_id", "count")
)

city_refunds.index.name = "city_normalized"


# Combine both results
city_net_gmv = city_gmv.join(
    city_refunds,
    how="left"
).fillna(0)

city_net_gmv["net_gmv"] = (
    city_net_gmv["delivered_gmv"] -
    city_net_gmv["refunded_gmv"]
)

city_net_gmv = city_net_gmv.sort_values(
    "net_gmv",
    ascending=False
)

print(city_net_gmv.round(2).to_string())

print("\nUnmatched refund records:", 
      len(refund_orders) - len(linked_refunds))
print("\n========== Q2 FINAL VALIDATION ==========")

print("Total since-launch delivered orders:",
      original_orders["order_id"].nunique())

print("Total since-launch delivered GMV:",
      round(original_orders["gmv"].sum(), 2))

print("Total linked since-launch refunds:",
      len(linked_refunds))

print("Total since-launch refunded GMV:",
      round(-linked_refunds["gmv"].sum(), 2))

print("Total city-wise Net GMV:",
      round(city_net_gmv["net_gmv"].sum(), 2))

print("Validation difference:",
      round(
          city_net_gmv["net_gmv"].sum()
          - (
              original_orders["gmv"].sum()
              + linked_refunds["gmv"].sum()
          ),
          2
      ))

# Diagnose unmatched refund records

print("\n========== UNMATCHED REFUND INVESTIGATION ==========")

# All original non-refund records
all_originals = df[
    (df["is_refund"] == False) &
    (df["is_test"] == False)
].copy()

all_originals["created_at_ist"] = pd.to_datetime(
    all_originals["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

all_originals = all_originals.rename(columns={
    "order_id": "original_order_id",
    "status": "original_status",
    "created_at_ist": "original_created_at"
})

# Link all refunds to all original records
refund_check = refund_orders.merge(
    all_originals[
        [
            "original_order_id",
            "original_status",
            "original_created_at"
        ]
    ],
    on="original_order_id",
    how="left",
    indicator=True
)

refund_check["original_period"] = "Not Found"

matched = refund_check["_merge"] == "both"

refund_check.loc[
    matched & (
        refund_check["original_created_at"] >= launch_date
    ),
    "original_period"
] = "Since Launch"

refund_check.loc[
    matched & (
        refund_check["original_created_at"] < launch_date
    ),
    "original_period"
] = "Before Launch"

print(
    refund_check.groupby(
        ["original_period", "original_status"],
        dropna=False
    ).size()
)

print("\nTotal refund records:", len(refund_check))
print("Matched original orders:", matched.sum())
print("Unmatched original orders:", (~matched).sum())

