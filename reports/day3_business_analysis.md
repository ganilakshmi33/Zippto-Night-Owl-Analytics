# Day 3 ? Business Analysis

## 1. Project Objective

Analyze Zippto's business performance after launching midnight?4 AM delivery on September 28, 2026. Compare Night and Day orders, customer behavior, delivery performance, refunds, and city-wise revenue.

## 2. Analysis Rules

- Night: 00:00?04:00 IST.
- Day: All other hours.
- Launch date: September 28, 2026.
- Use delivered, non-test orders for business metrics.
- Refunds must be linked to their original orders.
- Classify refunds using the original order timestamp.

## 3. Business Analysis Results

### Q1. Total Delivered Orders

**316,981 delivered orders** across all 16 weeks, after excluding test orders and refund records.

### Q2. City-wise Net GMV Since Launch

Net GMV = Delivered GMV ? Refunded GMV.

| City | Net GMV |
|---|---:|
| Bengaluru | ?3,21,23,771.74 |
| Mumbai | ?2,91,64,027.49 |
| Gurugram | ?1,70,17,372.66 |
| Hyderabad | ?1,68,15,852.52 |
| **Total** | **?9,51,21,024.41** |

Bengaluru generated the highest Net GMV.

- Since-launch delivered orders: 173,726
- Linked refunds: 5,677
- Pre-launch refunds excluded: 4,328
- Unmatched refunds: 0
- Validation difference: ?0.00

### Q3. Night Order Share Since Launch

- Total delivered orders: 173,726
- Night orders: 29,343
- Night order share: 16.89%

### Q4. Average Order Value

| Category | AOV |
|---|---:|
| Day | ?575.30 |
| Night | ?475.08 |

Night AOV is approximately 17.42% lower than Day AOV.

### Q5. On-Time Delivery Percentage

| Category | On-time orders | On-time percentage |
|---|---:|---:|
| Day | 96,136 | 66.58% |
| Night | 23,566 | 80.31% |

Night deliveries have a higher on-time delivery percentage.

### Q6. Contribution Margin per Order

| Category | Average contribution margin |
|---|---:|
| Day | ?97.17 |
| Night | -?21.52 |

Night deliveries are loss-making on a contribution-margin-per-order basis.

### Q7. City with Lowest Night Contribution Margin per Order

| City | Night orders | Average margin per order |
|---|---:|---:|
| Hyderabad | 5,061 | -?52.14 |
| Gurugram | 5,239 | -?50.65 |
| Mumbai | 8,973 | -?9.41 |
| Bengaluru | 10,070 | -?1.77 |

Hyderabad has the lowest average Night contribution margin per order. Gurugram has the largest total Night loss.

### Q8. Night Repeat Rate

- Night customers: 8,968
- Customers with 2 or more Night orders: 7,687
- Night repeat rate: 85.72%

This indicates repeat behavior but does not prove that Night delivery caused habit formation.

### Q9. Refund Rate ? Night vs Day

| Metric | Night | Day |
|---|---:|---:|
| Orders | 29,343 | 144,383 |
| Original GMV | ?1,39,40,154.26 | ?8,30,63,651.18 |
| Refunded GMV | ?3,78,998.28 | ?15,03,782.75 |
| Refund rate | 2.7188% | 1.8104% |

Refunds were linked to original delivered orders and classified using the original order timestamp. The 4,328 pre-launch refunds were excluded.

### Q10. Duplicate Order Rows

- Repeated order-ID rows identified: 3,702
- Exact duplicate rows: 1,133
- Exact duplicate rows are included within the 3,702; do not add them again.

### Q11. Raw UTC Timestamp Rows

102,224 raw records had timestamps explicitly marked in UTC.

### Q12. Free Delivery Experiment

Customer-level statistical validation:

- Control customers: 20,902
- Free Delivery customers: 21,098
- Control night orders/customer: 0.650129
- Free Delivery night orders/customer: 0.746706
- Frequency lift: 14.855%
- Frequency difference: +0.096577 orders/customer
- Frequency Welch p-value: 1.66 ? 10???
- Frequency bootstrap 95% CI: [0.066589, 0.125876]
- Contribution margin difference: -?19.1711 per assigned customer
- Contribution margin Welch p-value: 4.88 ? 10????
- Contribution margin bootstrap 95% CI: [-?20.5138, -?17.8551]

Free Delivery increased order frequency but significantly worsened contribution margin per assigned customer.

## 4. Final Business Findings

1. Bengaluru generated the highest Net GMV.
2. Night orders represented 16.89% of delivered orders since launch.
3. Night AOV was lower than Day AOV.
4. Night on-time delivery performance was higher than Day.
5. Night repeat rate was 85.72%.
6. Night operations had negative contribution margin per order.
7. Hyderabad had the lowest Night contribution margin per order.
8. Night refund rate was higher than Day.
9. Free Delivery increased order frequency but significantly worsened contribution margin per assigned customer.

## 5. Conclusion

Zippto's Night delivery service demonstrates customer demand, repeat behavior, and better on-time delivery performance. However, Night orders have lower AOV, higher refund rate, and negative contribution margin.

The free-delivery experiment increased order frequency but worsened contribution margin. Zippto should focus on improving Night unit economics before expanding the service or introducing broad free-delivery offers.
