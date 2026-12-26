
import pandas as pd
import json
import os

print("========== DAY 1: RAW DATA VALIDATION ==========")

# Raw data folder
raw_path = "data/raw"

# Expected files
expected_files = [
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv",
    "cost_sheet.json",
    "questions.md",
    "README.md"
]

print("\n1. FILE EXISTENCE CHECK")

for file in expected_files:
    path = os.path.join(raw_path, file)

    if os.path.exists(path):
        print(file, ": PASS")
    else:
        print(file, ": FAIL - File not found")

print("\n2. CSV DATASET VALIDATION")

csv_files = [
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv"
]

for file in csv_files:
    path = os.path.join(raw_path, file)

    try:
        data = pd.read_csv(path, low_memory=False)

        print(f"\nFile: {file}")
        print("Rows:", len(data))
        print("Columns:", len(data.columns))
        print("Column Names:", data.columns.tolist())
        print("Exact Duplicate Rows:", data.duplicated().sum())
        print("Total Missing Values:", data.isnull().sum().sum())
        print("Loading Status: PASS")

    except Exception as error:
        print(f"\nFile: {file}")
        print("Loading Status: FAIL")
        print("Error:", error)

print("\n3. JSON VALIDATION")

try:
    with open(
        os.path.join(raw_path, "cost_sheet.json"),
        "r"
    ) as file:
        cost_data = json.load(file)

    print("JSON Loading: PASS")
    print("Cost Sheet Content:")
    print(json.dumps(cost_data, indent=4))

except Exception as error:
    print("JSON Loading: FAIL")
    print("Error:", error)

print("\n4. DOCUMENT FILE VALIDATION")

for file in ["README.md", "questions.md"]:
    path = os.path.join(raw_path, file)

    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        print(f"\n{file}: PASS")
        print("Characters:", len(content))
        print("Preview:")
        print(content[:500])

    except Exception as error:
        print(f"{file}: FAIL")
        print("Error:", error)

print("\n========== DAY 1 VALIDATION FINISHED ==========")
