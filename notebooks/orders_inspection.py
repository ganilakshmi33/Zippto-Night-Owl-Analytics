
import pandas as pd

# Step 1: Read the original dataset
df = pd.read_csv("data/raw/orders.csv")

# Step 2: Count total rows
print("Total Rows:", len(df))

# Step 3: Display column names
print("\nColumn Names:")
print(df.columns.tolist())

# Step 4: Display first 5 records
print("\nFirst 5 Records:")
print(df.head())

# Step 5: Check dataset information
print("\nDataset Information:")
df.info()

# Step 6: Check missing values
print("\nMissing Values:")
print(df.isnull().sum())
