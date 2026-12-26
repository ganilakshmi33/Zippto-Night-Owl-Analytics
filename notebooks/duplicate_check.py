
import pandas as pd

# Read original dataset
df = pd.read_csv("data/raw/orders.csv")

# Check exact duplicate rows
exact_duplicates = df.duplicated().sum()

# Check repeated order IDs
duplicate_order_ids = df.duplicated(
    subset=["order_id"]
).sum()

print("Total Raw Rows:", len(df))

print("Exact Duplicate Rows:", exact_duplicates)

print("Repeated Order ID Rows:", duplicate_order_ids)

# Display duplicate records
print("\nExact Duplicate Samples:")
print(df[df.duplicated(keep=False)].head(10))

# Find repeated order IDs
repeated = df[
    df.duplicated(subset=["order_id"], keep=False)
]

print("\nRepeated Order ID Samples:")

print(
    repeated[
        ["order_id", "customer_id", "status", "gmv", "source_system"]
    ].head(20).to_string(index=False)
)

# Check refund IDs
refund_ids = df[
    df["order_id"].astype(str).str.endswith("-R")
]

print("\nRows with -R order IDs:", len(refund_ids))

print("\nStatus Distribution:")
print(df["status"].value_counts())

# Check refund records
refunds = df[df["status"] == "REFUNDED"].copy()

print("\nRefund Record Analysis")

print("Total Refund Records:", len(refunds))

print("\nRefund ID Samples:")
print(
    refunds[["order_id", "status", "gmv"]]
    .head(10)
    .to_string(index=False)
)

print("\nRefund IDs ending with -R:")
print(
    refunds["order_id"].astype(str).str.endswith("-R").sum()
)

print("\nExact Duplicate Refund Rows:")
print(refunds.duplicated().sum())

# Refund linkage verification

refunds = df[df["status"] == "REFUNDED"].copy()

# Remove -R suffix to get original order ID
refunds["base_order_id"] = (
    refunds["order_id"].astype(str).str.removesuffix("-R")
)

# Get non-refund order IDs
normal_ids = set(
    df.loc[
        ~df["order_id"].astype(str).str.endswith("-R"),
        "order_id"
    ].astype(str)
)

print("\nRefund Linkage Verification")
print("Refund records:", len(refunds))

print(
    "Refund base IDs found in original orders:",
    refunds["base_order_id"].isin(normal_ids).sum()
)

print(
    "Refund base IDs NOT found:",
    (~refunds["base_order_id"].isin(normal_ids)).sum()
)

print("\nUnmatched Refund Samples:")
print(
    refunds[
        ~refunds["base_order_id"].isin(normal_ids)
    ][["order_id", "base_order_id", "customer_id", "gmv"]]
    .head(10)
    .to_string(index=False)
)

# Exact duplicate breakdown

duplicate_rows = df[df.duplicated(keep=False)].copy()

print("\nDuplicate Row Status Distribution:")
print(duplicate_rows["status"].value_counts())

print("\nDuplicate Rows by Order ID Type:")
print(
    duplicate_rows["order_id"]
    .astype(str)
    .str.endswith("-R")
    .value_counts()
)

print("\nDuplicate Rows by Status and Order ID Type:")
print(
    duplicate_rows.assign(
        is_refund_id=duplicate_rows["order_id"]
        .astype(str)
        .str.endswith("-R")
    ).groupby(["status", "is_refund_id"]).size()
)

# Check duplicate order IDs and their row counts

duplicate_id_counts = (
    df[df.duplicated(subset=["order_id"], keep=False)]
    .groupby("order_id")
    .size()
    .sort_values(ascending=False)
)

print("\nTop 15 Repeated Order IDs:")
print(duplicate_id_counts.head(15))

print("\nNumber of Order IDs appearing more than once:")
print(len(duplicate_id_counts))

print("\nMaximum repetitions of one Order ID:")
print(duplicate_id_counts.max())


# Check whether repeated order IDs have different records

repeated_ids = df[
    df.duplicated(subset=["order_id"], keep=False)
]

different_records = (
    repeated_ids.groupby("order_id")
    .nunique()
)

non_identical_ids = different_records[
    different_records.drop(columns=[]).gt(1).any(axis=1)
]

print("\nRepeated IDs with different values:")
print(len(non_identical_ids))

print("\nSample non-identical records:")
print(
    repeated_ids[
        repeated_ids["order_id"].isin(non_identical_ids.index)
    ].head(10).to_string(index=False)
)
# Identify columns causing differences in repeated IDs

repeated_ids = df[
    df.duplicated(subset=["order_id"], keep=False)
]

column_differences = {}

for column in df.columns:
    if column == "order_id":
        continue

    unique_counts = repeated_ids.groupby("order_id")[column].nunique()

    column_differences[column] = (
        unique_counts > 1
    ).sum()

print("\nColumns with different values in repeated IDs:")

for column, count in sorted(
    column_differences.items(),
    key=lambda x: x[1],
    reverse=True
):
    print(f"{column}: {count}")

# Inspect selected repeated order IDs

sample_ids = ["O0043043", "O0120949", "O0284371"]

for order_id in sample_ids:
    print(f"\nRecords for Order ID: {order_id}")

    print(
        df[df["order_id"] == order_id]
        [["order_id", "city", "created_at", "source_system"]]
        .to_string(index=False)
    )
# Check timestamp formats

created = df["created_at"].astype(str)

utc_count = created.str.endswith("Z").sum()
non_utc_count = len(created) - utc_count

print("\nTimestamp Format Analysis")
print("Total rows:", len(df))
print("UTC timestamps ending with Z:", utc_count)
print("Timestamps without Z:", non_utc_count)

print("\nUTC Timestamp Samples:")
print(created[created.str.endswith("Z")].head(5).to_string(index=False))

print("\nNon-UTC Timestamp Samples:")
print(created[~created.str.endswith("Z")].head(5).to_string(index=False))

# Timestamp format by source system

df["has_utc_z"] = (
    df["created_at"].astype(str).str.endswith("Z")
)

print("\nTimestamp format by source system:")
print(
    pd.crosstab(
        df["source_system"],
        df["has_utc_z"]
    )
)

print("\nSample records:")
print(
    df[["order_id", "source_system", "created_at", "has_utc_z"]]
    .sample(10, random_state=42)
    .to_string(index=False)
)