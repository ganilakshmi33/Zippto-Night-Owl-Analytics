# ZIPPTO PROJECT
# DAY 1 – DATASET UNDERSTANDING DOCUMENTATION

## 1. Project Overview

Zippto is a 10-minute grocery delivery application.

The project focuses on analyzing midnight-to-4 AM deliveries,
customer behavior, delivery performance, refunds, discounts,
unit economics, and a free delivery experiment.

The main objective is to evaluate whether night-time delivery
is profitable and whether it helps build customer habits.

## 2. Dataset Overview

The project provides the following 9 raw data files.

| File Name | Description |
|---|---|
| orders.csv | Contains order transaction details |
| customers.csv | Contains customer information |
| stores.csv | Contains store information |
| riders.csv | Contains rider information |
| experiment_assignment.csv | Contains treatment and control assignments |
| cost_rider_by_hour.csv | Contains rider costs by hour |
| cost_sheet.json | Contains business cost assumptions |
| questions.md | Contains 12 business questions |
| README.md | Contains project instructions and dataset details |

## 3. Orders Dataset

The orders dataset contains the following important fields:

- order_id
- customer_id
- store_id
- rider_id
- city
- created_at
- source_system
- status
- gmv
- discount
- delivery_fee
- promo_code
- promised_minutes
- delivered_minutes
- is_test

Initial dataset size:
- Total rows: 340,249
- Total columns: 15

## 4. Dataset Relationships

The datasets are connected using common identifiers.

- customer_id connects orders with customers.
- store_id connects orders with stores.
- rider_id connects orders with riders.
- Experiment assignment connects customers with experiment groups.

These relationships help analyze customer behavior,
store performance, rider costs, and experiment results.

## 5. Business Scenario

Zippto launched midnight-to-4 AM grocery delivery
in four cities.

The company randomly assigned 50% of users to a
free delivery treatment group and the remaining users
to a control group.

The analysis evaluates:
- Night vs Day order performance
- Customer repeat behavior
- Delivery performance
- Refunds and discounts
- Contribution margin
- Experiment effectiveness

## 6. Project Business Questions

The project contains 12 business questions covering:

1. Total delivered orders after cleaning.
2. Net GMV by city since launch.
3. Night order share since launch.
4. Night vs Day AOV.
5. Night vs Day on-time delivery percentage.
6. Night vs Day contribution margin per order.
7. City with the most negative night contribution margin.
8. Night repeat rate.
9. Night vs Day refund rate.
10. Duplicate order rows removed.
11. Raw rows with UTC timestamps.
12. Free delivery experiment performance.

## 7. Initial Data Quality Observations

During initial inspection, the following issues were identified:

- Duplicate order records.
- Repeated order IDs.
- Mixed UTC and IST timestamps.
- Inconsistent city names.
- Missing values.
- Test orders.
- Refunds represented as negative GMV records.

These issues were investigated during Day 2 data cleaning.

## 8. Project Cost Assumptions

The project provides the following cost assumptions:

- Gross margin on goods: 22%
- Packaging cost per order: ₹7
- Night store cost per store per night: ₹2,300

Rider costs are provided separately in cost_rider_by_hour.csv.

## 9. Tools and Technologies

- Python
- Pandas
- JSON
- Jupyter/Python scripts
- VS Code

## 10. Conclusion

Day 1 focused on understanding the Zippto business
scenario, raw datasets, data structure, relationships,
business questions, and initial data quality issues.

The findings from this stage were used to plan
the data cleaning process in Day 2.
