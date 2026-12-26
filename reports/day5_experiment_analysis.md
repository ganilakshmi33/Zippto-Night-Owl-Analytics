# Day 5 – Experiment Analysis

## 1\. Experiment Objective

The objective is to evaluate whether free delivery increases midnight–4 AM order frequency and whether the increase is profitable for Zippto.

Two groups were compared:

* **Control:** Customers paid the normal delivery fee.
* **Treatment:** Customers received free delivery.

## 2\. Randomization Check

|Metric|Result|
|-|-:|
|Total assigned customers|42,000|
|Control customers|20,902 (49.77%)|
|Free Delivery customers|21,098 (50.23%)|
|Duplicate customer IDs|0|
|Missing values|0|

The assignment distribution is approximately balanced.

## 3\. Night Order Frequency

|Metric|Control|Free Delivery|
|-|-:|-:|
|Assigned users|20,902|21,098|
|Night orders|13,589|15,754|
|Average orders per user|0.6501|0.7467|

Observed order frequency lift: **14.86%**

Mann–Whitney U test:

* P-value: 0.01605
* Result: Statistically significant.

95% Confidence Interval for mean difference:

* Lower: 0.0679
* Upper: 0.1267

The treatment group showed higher night order frequency.

## 4\. Conversion Rate Analysis

|Metric|Control|Free Delivery|
|-|-:|-:|
|Converted customers|4,426|4,542|
|Conversion rate|21.18%|21.53%|

Observed relative conversion lift: **1.67%**

Chi-square test:

* P-value: 0.38375
* Result: Not statistically significant.

There is insufficient evidence that free delivery increased the proportion of customers placing at least one night order.

## 5\. Average Order Value (AOV)

|Metric|Control|Free Delivery|
|-|-:|-:|
|Total orders|13,589|15,754|
|Total GMV|₹64,48,561.05|₹74,91,593.21|
|AOV|₹474.54|₹475.54|

Mann–Whitney U test:

* P-value: 0.83225
* Result: Not statistically significant.

There is no statistically significant evidence of an AOV difference.

## 6\. Contribution Margin Analysis

|Metric|Control|Free Delivery|
|-|-:|-:|
|Total orders|13,589|15,754|
|Total contribution margin|-₹1,12,991.48|-₹5,18,521.94|
|Average margin per order|-₹8.31|-₹32.91|
|Margin per assigned user|-₹5.41|-₹24.58|

Average contribution margin difference per order: **-₹24.60**

95% Confidence Interval:

* Lower: -₹25.89
* Upper: -₹23.31

Mann–Whitney U test:

* Displayed p-value: 0.0 (rounded by software; not necessarily exactly zero).
* Result: Statistically significant.

The free delivery group had substantially lower contribution margin per order.

## 7\. Week-wise Novelty Analysis

|Week|Order Frequency Lift|
|-|-:|
|Week 1|36.57%|
|Week 2|27.19%|
|Week 3|12.05%|
|Week 4|14.42%|
|Week 5|10.19%|
|Week 6|12.51%|
|Week 7|7.47%|
|Week 8|-0.03%|

The treatment effect was strongest during the first two weeks and declined over time. By Week 8, the difference was almost zero.

This pattern is consistent with a possible novelty effect, although it does not independently prove the cause.

## 8\. Final Business Findings

1. Free delivery increased observed night order frequency.
2. Conversion rate did not show a statistically significant improvement.
3. AOV did not show a statistically significant improvement.
4. Contribution margin was significantly worse in the treatment group.
5. The order frequency advantage declined over the eight-week period.

## 9\. CFO Recommendation

Do not roll out free delivery to all night customers under the current cost structure.

The experiment indicates higher order frequency but weaker contribution margin. Further testing should evaluate targeted offers, minimum order values, and limited-time promotions while monitoring incremental contribution margin.

## 10\. Validation Summary

* Unique experiment assignment IDs: Passed.
* Missing contribution margins: None.
* Missing rider costs: None.
* Zero-order store-nights: 0.

**Note:** These are the observed results from the current analysis scripts. Final sign-off requires checking timestamp timezone handling, customer-level statistical uncertainty, and experiment data consistency.

