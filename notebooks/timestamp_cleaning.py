
import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

# Select rows based on source system
app_mask = df["source_system"] == "app"
legacy_mask = df["source_system"] == "legacy_pos"

# Create a new IST timestamp column
created_at_ist = pd.Series(
    pd.NaT,
    index=df.index,
    dtype="datetime64[ns, Asia/Kolkata]"
)

# App timestamps are already in IST
created_at_ist.loc[app_mask] = (
    pd.to_datetime(df.loc[app_mask, "created_at"])
    .dt.tz_localize("Asia/Kolkata")
)

# Legacy POS timestamps are in UTC
created_at_ist.loc[legacy_mask] = (
    pd.to_datetime(df.loc[legacy_mask, "created_at"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
)

# Add standardized timestamps
df["created_at_ist"] = created_at_ist

print("Original rows:", len(df))
print("Converted timestamps:", df["created_at_ist"].notna().sum())
print("Missing IST timestamps:", df["created_at_ist"].isna().sum())

print("\nSample converted timestamps:")
print(df[["source_system", "created_at", "created_at_ist"]].head(10))

print("\nUnique city names:")
print(sorted(df["city"].dropna().unique()))

print("\nTotal unique city values:")
print(df["city"].nunique())

# Remove extra spaces and convert city names to lowercase
df["city_normalized"] = df["city"].str.strip().str.lower()

# Map city variations to standard names
city_mapping = {
    "blr": "Bengaluru",
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyd": "Hyderabad",
    "hyderabad": "Hyderabad"
}

df["city_normalized"] = df["city_normalized"].map(city_mapping)

print("\nStandardized city counts:")
print(df["city_normalized"].value_counts())

print("\nUnique standardized cities:")
print(df["city_normalized"].unique())

print("\nMissing normalized city values:")
print(df["city_normalized"].isna().sum())
# Check repeated order IDs after timestamp and city normalization

print("\nRepeated order ID analysis:")

repeated_mask = df.duplicated(
    subset=["order_id"],
    keep=False
)

repeated_orders = df[repeated_mask].copy()

print("Rows belonging to repeated order IDs:", len(repeated_orders))

print(
    "Unique repeated order IDs:",
    repeated_orders["order_id"].nunique()
)

# Check whether business details match after normalization
comparison_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "city_normalized",
    "created_at_ist",
    "status",
    "gmv",
    "discount",
    "delivery_fee"
]

print("\nRepeated records sample:")
print(
    repeated_orders[
        ["order_id"] + comparison_columns
    ].head(10).to_string(index=False)
)
# Compare business details within repeated order IDs

comparison_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "city_normalized",
    "created_at_ist",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

variation_counts = (
    repeated_orders
    .groupby("order_id")[comparison_columns]
    .nunique()
)

# Count order IDs having differences in each column
different_values = (variation_counts > 1).sum()

print("\nRepeated Order ID differences:")
print(different_values)

print("\nOrder IDs with any business detail differences:")
print((variation_counts > 1).any(axis=1).sum())

# Separate original orders and refund records

df["is_refund"] = df["order_id"].astype(str).str.endswith("-R")

print("\nOriginal order rows:", (~df["is_refund"]).sum())
print("Refund rows:", df["is_refund"].sum())

print("\nStatus distribution:")
print(df["status"].value_counts())

print("\nRefund rows with positive GMV:")
print((df.loc[df["is_refund"], "gmv"] > 0).sum())

print("\nRefund rows with negative GMV:")
print((df.loc[df["is_refund"], "gmv"] < 0).sum())

# Separate original orders and refunds
original_orders = df[~df["is_refund"]].copy()
refund_orders = df[df["is_refund"]].copy()

# Check duplicates separately
print("\nOriginal order duplicate analysis:")
print("Total rows:", len(original_orders))
print("Unique order IDs:", original_orders["order_id"].nunique())
print(
    "Duplicate order IDs:",
    original_orders["order_id"].duplicated().sum()
)

print("\nRefund duplicate analysis:")
print("Total rows:", len(refund_orders))
print("Unique refund IDs:", refund_orders["order_id"].nunique())
print(
    "Duplicate refund IDs:",
    refund_orders["order_id"].duplicated().sum()
)

# Check source systems for repeated original orders
repeated_original = original_orders[
    original_orders.duplicated(
        subset=["order_id"],
        keep=False
    )
]

print("\nRepeated orders by source system:")
print(
    repeated_original.groupby("source_system")["order_id"].count()
)

# Inspect duplicate refund records
duplicate_refunds = refund_orders[
    refund_orders.duplicated(
        subset=["order_id"],
        keep=False
    )
].sort_values("order_id")

print("\nDuplicate refund records:")
print(
    duplicate_refunds[
        ["order_id", "source_system", "customer_id",
         "created_at_ist", "status", "gmv"]
    ].head(20).to_string(index=False)
)

print("\nDuplicate refund ID count:")
print(duplicate_refunds["order_id"].nunique())

refund_check = (
    duplicate_refunds
    .groupby("order_id")[
        ["customer_id", "created_at_ist",
         "status", "gmv", "discount", "delivery_fee"]
    ]
    .nunique()
)

print("\nRefund duplicate comparison:")
print((refund_check > 1).sum())

print(
    "\nRefund IDs with different business details:",
    (refund_check > 1).any(axis=1).sum()
)

# Complete refund duplicate validation

refund_business_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "city_normalized",
    "created_at_ist",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

refund_full_check = (
    duplicate_refunds
    .groupby("order_id")[refund_business_columns]
    .nunique(dropna=False)
)

print("\nComplete refund validation:")
print((refund_full_check > 1).sum())

print(
    "\nRefund IDs with business differences:",
    (refund_full_check > 1).any(axis=1).sum()
)

print("\nRefund duplicate group sizes:")
print(refund_orders.groupby("order_id").size().value_counts())


# Create cleaned refund dataset
refund_cleaned = refund_orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
)

print("\nRefund cleaning results:")
print("Before cleaning:", len(refund_orders))
print("After cleaning:", len(refund_cleaned))
print(
    "Removed duplicate copies:",
    len(refund_orders) - len(refund_cleaned)
)
print(
    "Unique refund IDs after cleaning:",
    refund_cleaned["order_id"].nunique()
)

# Remove duplicate copies from original orders
original_orders_cleaned = original_orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
)

print("\nOriginal orders cleaning results:")
print("Before cleaning:", len(original_orders))
print("After cleaning:", len(original_orders_cleaned))
print(
    "Removed duplicate copies:",
    len(original_orders) - len(original_orders_cleaned)
)
print(
    "Unique order IDs:",
    original_orders_cleaned["order_id"].nunique()
)

# Combine cleaned original orders and refunds
cleaned_orders = pd.concat(
    [original_orders_cleaned, refund_cleaned],
    ignore_index=True
)

print("\nFinal cleaned dataset:")
print("Total rows:", len(cleaned_orders))
print("Unique order IDs:", cleaned_orders["order_id"].nunique())
print("Missing values:", cleaned_orders.isnull().sum().sum())

print("\nMissing values by column:")
print(cleaned_orders.isnull().sum())

print("\nMissing percentage by column:")
print(
    (cleaned_orders.isnull().mean() * 100).round(2)
)

print("\nMissing delivered_minutes by status:")

print(
    cleaned_orders[
        cleaned_orders["delivered_minutes"].isnull()
    ]["status"].value_counts()
)

print("\nMissing promo_code by status:")

print(
    cleaned_orders[
        cleaned_orders["promo_code"].isnull()
    ]["status"].value_counts()
)

# Check delivered orders
delivered_check = cleaned_orders[
    cleaned_orders["status"] == "DELIVERED"
]

print("\nDelivered orders:", len(delivered_check))

print(
    "Missing delivery times in DELIVERED:",
    delivered_check["delivered_minutes"].isnull().sum()
)

if delivered_check["delivered_minutes"].isnull().sum() == 0:
    print("OK - No missing delivery times in DELIVERED orders")
else:
    print("WARNING - Missing delivery times found")

# Final Dataset Validation

print("\n========== FINAL VALIDATION ==========")

print("Total rows:", len(cleaned_orders))

print(
    "Unique order IDs:",
    cleaned_orders["order_id"].nunique()
)

print(
    "Duplicate order IDs:",
    cleaned_orders["order_id"].duplicated().sum()
)

print("\nStatus Distribution:")
print(cleaned_orders["status"].value_counts())

print("\nMissing Values:")
print(cleaned_orders.isnull().sum().sum())

if (
    len(cleaned_orders)
    == cleaned_orders["order_id"].nunique()
):
    print("\nOK - No duplicate order IDs found")
else:
    print("\nWARNING - Duplicate order IDs found")
import os

os.makedirs("data/processed", exist_ok=True)

cleaned_orders.to_csv(
    "data/processed/cleaned_orders.csv",
    index=False
)

print("\nOK - Cleaned dataset saved successfully!")
print("File: data/processed/cleaned_orders.csv")