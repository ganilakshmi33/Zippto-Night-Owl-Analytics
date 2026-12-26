# Zippto Night Owl Launch – Business & Data Analytics



## 1. Project Overview



Zippto is a 10-minute grocery delivery business. This project analyzes the launch performance of its Night Owl delivery service to understand customer behavior, operational efficiency, revenue, and profitability.



The project uses Python-based data analysis and an interactive Streamlit dashboard to evaluate business performance and provide data-driven recommendations.



**Project Details**

- **Business:** Zippto – 10-Minute Grocery Delivery

- **Launch Date:** 28 September 2026

- **Analysis Period:** 16 Weeks

- **Night Hours:** 12:00 AM – 4:00 AM IST

- **Project Type:** Business Analytics & Data Analysis



## 2. Business Objectives



- Analyze Night Owl order performance and customer demand.

- Compare Day and Night delivery performance.

- Evaluate revenue, operating costs, and contribution margin.

- Identify cities with poor Night-time unit economics.

- Analyze refund rates and repeat customer behavior.

- Measure the impact of a Free Delivery experiment.

- Build an interactive dashboard for business monitoring.

- Provide actionable business recommendations.



## 3. Key Business Findings



### 3.1 Order Performance



- Total cleaned delivered orders across the 16-week analysis period: **316,981**

- Delivered orders since launch: **173,726**

- Night orders since launch: **29,343**

- Night share of orders: **16.89%**



### 3.2 Day vs Night Performance



| Metric | Day | Night |

|---|---:|---:|

| Average Order Value | ₹575.30 | ₹475.08 |

| On-time Delivery Rate | 66.58% | 80.31% |

| Contribution Margin per Order | ₹97.17 | -₹21.52 |



**Finding:** Night delivery has a lower average order value and negative contribution margin per order, despite a higher on-time delivery rate.



### 3.3 City-Level Night Performance



| City | Night CM per Order |

|---|---:|

| Bengaluru | -₹1.77 |

| Mumbai | -₹9.41 |

| Gurugram | -₹50.65 |

| Hyderabad | -₹52.14 |



**Finding:** Hyderabad has the worst Night contribution margin per order, while Gurugram has the largest total Night contribution loss.



### 3.4 Refund Analysis



| Metric | Refund Rate |

|---|---:|

| Day | 1.81% |

| Night | 2.72% |



**Finding:** The Night refund rate is approximately 1.50 times the Day refund rate.



Refund records were linked to their original orders using the order ID.



### 3.5 Free Delivery Experiment



The experiment included **42,000 assigned customers**, divided into control and treatment groups.



Key results:



- Average orders per customer increased by approximately **14.86%** in the Free Delivery group.

- The increase in order frequency was statistically significant.

- Conversion rate and average order value did not show statistically significant improvements.

- Average contribution margin per customer decreased by approximately **₹19.17** in the treatment group compared with the control group.

- Welch's t-test p-value: 1.66 × 10⁻¹⁰.

- 95% bootstrap confidence interval for frequency lift: 6.66% to 12.59%.


**Business Recommendation:** Avoid a broad Free Delivery rollout under the current cost structure. Increased order frequency does not necessarily mean increased profitability.



## 4. Unit Economics



Contribution margin measures the amount remaining after deducting the relevant operating costs from net revenue.



**Net Revenue Formula**



Net Revenue = 22% × (GMV − Discount) + Delivery Fee



**Contribution Margin Formula**



Contribution Margin = Net Revenue − Rider Cost − Packaging Cost − Store Cost



### Cost Assumptions



- Packaging cost: ₹7 per order.

- Night-enabled store cost: ₹2,300 per store per night.

- Rider cost varies by hour.

- Zero-order store-nights are included in total store cost.



## 5. Interactive Streamlit Dashboard



The project includes an interactive dashboard developed using Streamlit.

### Live Dashboard

[Open Zippto Business Dashboard](https://zippto-night-owl-analytics-epcwtaecep6zvbgxtei6b6.streamlit.app/)


### Dashboard Features



- KPI monitoring

- City-level performance analysis

- Day vs Night comparison

- Weekly performance analysis

- Experiment group comparison

- Contribution margin analysis

- Operating cost analysis

- Interactive filters and business drilldowns

- Data validation checks



### Dashboard KPIs



- Total Orders

- Gross GMV

- Average Order Value

- On-time Delivery Rate

- Repeat Customer Rate

- Contribution Margin per Order



## 6. Technology Stack



| Technology | Purpose |

|---|---|

| Python | Data analysis and application development |

| Pandas | Data cleaning and manipulation |

| NumPy | Numerical calculations |

| SciPy | Statistical analysis and hypothesis testing |

| Streamlit | Interactive dashboard |

| ReportLab | PDF report generation |

| Git | Version control |

| GitHub | Project hosting and portfolio presentation |


## 7. Project Structure

```text
Zippto_Analysis/
├── app.py
├── create_cfo_pdf.py
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── day1_validation.py
│   ├── day3_validation.py
│   ├── day4_cost_inspection.py
│   ├── day4_validation.py
│   ├── day5_experiment_analysis.py
│   ├── day6_dashboard_validation.py
│   ├── duplicate_check.py
│   ├── eda_overview.py
│   ├── final_validation.py
│   ├── orders_inspection.py
│   └── timestamp_cleaning.py
└── reports/
    ├── day1_dataset_understanding.md
    ├── day2_data_cleaning.md
    ├── day3_business_analysis.md
    ├── day4_unit_economics.md
    ├── day5_experiment_analysis.md
    ├── day6_dashboard_validation.md
    ├── final_cfo_recommendation.md
    └── final_cfo_recommendation.pdf
```





## 8. How to Run the Project



### Prerequisites

- Python 3.10 or later

- pip package manager



### Install dependencies



```bash

pip install -r requirements.txt

```


### Dataset Loading

The application automatically downloads the required project dataset and prepares the cleaned data when needed.

An internet connection is required for the initial dataset download. Raw datasets are excluded from this public repository.



### Start the dashboard



```bash

python -m streamlit run app.py

```



## 9. Project Reports



Detailed analysis is available in the `reports/` folder:



1. Dataset Understanding

2. Data Cleaning

3. Business Analysis

4. Unit Economics

5. Experiment Analysis

6. Dashboard Validation

7. Final CFO Recommendation (Markdown)

8. [Download Final CFO Recommendation PDF](reports/final_cfo_recommendation.pdf)



## 10. Dashboard Validation



The dashboard was independently validated using a separate Python script.



- Total checks: 26

- Passed: 26

- Failed: 0

- Final status: ALL CHECKS PASSED



Validation covered data integrity, dashboard KPIs, Night costs, Day/Night reconciliation, and Hyderabad Night filters.



## 11. Final Business Recommendation



Night Owl attracts customer demand, but its current unit economics are not sustainable across all cities.



Recommended actions:



1. Investigate high Night operating costs, especially in Hyderabad and Gurugram.

2. Improve Night-time contribution margin.

3. Monitor refund rates and customer experience.

4. Avoid broad Free Delivery incentives under the current cost structure.

5. Continue monitoring city-level performance through the dashboard.



The business should prioritize profitable growth rather than focusing only on order volume.



## 12. Disclaimer



This project is an analytical case study based on the supplied project dataset and stated business cost assumptions. Findings and recommendations apply to the analyzed period and assumptions.



