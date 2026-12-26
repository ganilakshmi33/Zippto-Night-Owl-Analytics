# Zippto Project – Day 2: Data Cleaning Report

## 1. Dataset Overview
- Original records: 340,249
- Final cleaned records: 336,547
- Columns: 18
- Data source: orders.csv

## 2. Data Quality Issues Identified
- Duplicate order IDs
- Duplicate refund records
- Mixed UTC and IST timestamps
- Inconsistent city names
- Missing values
- Test orders

## 3. Cleaning Operations
- Identified and removed duplicate records.
- Separated refund records from original orders.
- Converted timestamps into Asia/Kolkata (IST).
- Standardized city names into four cities:
  Bengaluru, Mumbai, Gurugram, Hyderabad.
- Added an is_refund flag.
- Preserved valid missing values instead of filling them incorrectly.
- Identified test orders using the is_test column.

## 4. Final Dataset Summary

| Metric | Result |
|---|---:|
| Final records | 336,547 |
| Columns | 18 |
| Duplicate order IDs | 0 |
| Delivered orders | 317,851 |
| Refund records | 10,005 |
| Cancelled orders | 8,691 |
| Test records | 900 |
| Standardized cities | 4 |

## 5. Missing Values
- promo_code: 277,807
- delivered_minutes: 18,696
- Other columns: No missing values

Missing values were preserved where they were meaningful.

## 6. Final Validation
- Duplicate ID check: PASS
- Missing order ID check: PASS
- Missing customer ID check: PASS
- Missing city check: PASS
- Four standardized cities check: PASS

## 7. Output File
data/processed/cleaned_orders.csv

## 8. Conclusion
The raw dataset was cleaned, standardized, and validated.
The cleaned dataset is ready for further business analysis,
subject to the remaining project-specific validation checks.
