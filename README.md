# Customer Churn Lab

Product analytics case study using the IBM Telco Customer Churn dataset.

This project is intentionally different from my dashboard and finance report projects. It is written like a product-team case study: customer segments, churn drivers, revenue at risk, and retention experiments.

## Business Question

Which customer groups should a product or retention team focus on first?

## Dataset

IBM Telco Customer Churn sample dataset.

- 7,043 original rows
- 7,032 usable customer records after cleaning `TotalCharges`
- service information, contract type, payment method, charges, tenure, and churn outcome

The raw CSV is not committed. Processed summaries and static case-study assets are included.

## Key Results

| Metric | Value |
| --- | ---: |
| Customers analyzed | 7,032 |
| Churned customers | 1,869 |
| Overall churn rate | 26.6% |
| Monthly revenue at risk | $139K |
| Month-to-month churn rate | 42.7% |
| New customer churn rate | 53.3% |
| Fiber customer churn rate | 41.9% |

## Main Insight

Churn is concentrated in early-tenure, month-to-month customers, especially fiber customers and customers paying by electronic check.

## Deliverable

Open the case study locally:

```text
case_study/index.html
```

Live case study:

```text
https://ilyassfcb11-lgtm.github.io/customer-churn-lab/
```

## Skills Demonstrated

- Python data cleaning
- product analytics
- churn segmentation
- revenue-at-risk analysis
- retention experiment design
- static SVG chart generation
- business case-study writing
