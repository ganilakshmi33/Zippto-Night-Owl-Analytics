
import pandas as pd

# Load cleaned dataset
df = pd.read_csv(
    "data/processed/cleaned_orders.csv",
    low_memory=False
)

print("========== FINAL DATA VALIDATION ==========")

# 1. Dataset size
print("\n1. Dataset Size:")
print("Total rows:", len(df))
print("Total columns:", len(df.columns))

# 2. Duplicate check
print("\n2. Duplicate Order ID Check:")
print("Duplicate IDs:", df["order_id"].duplicated().sum())

# 3. Missing values
print("\n3. Missing Values:")
print(df.isnull().sum())

# 4. City validation
print("\n4. City Names:")
print(df["city_normalized"].value_counts())

# 5. Status validation
print("\n5. Order Status:")
print(df["status"].value_counts())

# 6. Refund validation
print("\n6. Refund Records:")
print("Refund rows:", df["is_refund"].sum())

# 7. Test orders
print("\n7. Test Orders:")
print("Test rows:", df["is_test"].sum())

# 8. Final checks
print("\n========== VALIDATION SUMMARY ==========")

checks = {
    "No duplicate order IDs": df["order_id"].is_unique,
    "No missing order IDs": df["order_id"].notna().all(),
    "No missing customer IDs": df["customer_id"].notna().all(),
    "No missing city names": df["city_normalized"].notna().all(),
    "Only 4 standardized cities": set(df["city_normalized"].unique()) == {
        "Bengaluru", "Mumbai", "Gurugram", "Hyderabad"
    }
}

for check, result in checks.items():
    print(check, ":", "PASS" if result else "FAIL")
