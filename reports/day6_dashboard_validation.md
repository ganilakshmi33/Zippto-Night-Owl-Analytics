# Day 6 – Zippto Business Dashboard

## 1\. Objective

Develop an interactive Streamlit dashboard to monitor Zippto business performance after the Night Owl launch.

## 2\. Technology Stack

* Python
* Pandas
* Streamlit
* CSV datasets

## 3\. Dashboard Filters

* City
* Hour Band (All, Night, Day)
* Week
* Experiment Group

## 4\. Key Performance Indicators

### All Hours

* Delivered Orders: 173,726
* Gross GMV: ₹97,003,805.44
* Average Order Value: ₹558.37
* On-Time Delivery: 68.90%
* Repeat Rate: 84.40%
* Contribution Margin per Order: ₹77.13

### Night Only

* Delivered Orders: 29,343
* Gross GMV: ₹13,940,154.26
* Average Order Value: ₹475.08
* On-Time Delivery: 80.31%
* Repeat Rate: 85.72%
* Contribution Margin per Order: -₹21.52

## 5\. Night Operating Costs

* Rider Cost: ₹1,701,894
* Packaging Cost: ₹205,401
* Night Store Cost: ₹2,060,800
* Total Night Contribution Margin: -₹631,513.43

## 6\. Dashboard Visualizations

* City-wise order analysis
* Night vs Day order comparison
* Customer and delivery metrics
* Cost overview
* Order-level drilldown table

## 7\. Data Validation

* Night orders: 29,343
* Night store-date combinations: 896
* Night store cost allocated: ₹2,060,800
* Missing rider costs: 0
* Missing experiment assignments: 0
* Missing contribution margins: 0

## 8\. Business Insight

Night operations generate negative contribution margin of approximately ₹21.52 per order. Operational costs need to be optimized before expanding the Night Owl service.

## 9\. Conclusion

The interactive dashboard supports business monitoring through filters, KPI summaries, cost analysis, and order-level drilldown.



## 10. Automated Dashboard Validation



An independent Python validation script was created at `notebooks/day6\_dashboard\_validation.py` to verify dashboard calculations against the cleaned source datasets.



### Validation Results



| Validation Area                | Checks Passed |

| ------------------------------ | ------------: |

| Required source columns        |           4/4 |

| Data integrity                 |           5/5 |

| All Hours dashboard KPIs       |           6/6 |

| Night dashboard KPIs and costs |           8/8 |

| Day/Night reconciliation       |           2/2 |

| Hyderabad Night filter         |           1/1 |

| **Total**                      |     **26/26** |



### Key Verified Results



- All Hours orders: 173,726

- Night orders: 29,343

- All Hours CM/order: ₹77.13

- Night CM/order: -₹21.52

- Night rider cost: ₹1,701,894

- Night packaging cost: ₹205,401

- Night allocated store cost: ₹2,060,800

- Hyderabad Night orders: 5,061



### Final Validation Status



**Result: ALL CHECKS PASSED**



- Total checks: 26

- Passed: 26

- Failed: 0



The automated validation independently reconstructed the dashboard calculations and confirmed that the tested KPIs, cost figures, and filter results matched the expected values.






