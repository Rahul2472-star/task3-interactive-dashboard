# Task 3 Deep-Dive Analysis Report

## Objective

Task 3 answers a more complex business problem by defining core KPIs, performing a customer segmentation deep-dive, and building an interactive dashboard.

## Business Question

Which customer groups produce the most realized sales, and which groups need retention or recovery action because of returns and cancellations?

## Dataset

- Source dataset: `data/cleaned_sales_transactions.csv`
- Rows analyzed: 138
- Customers analyzed: 15
- Date range: 2025-01-01 to 2025-06-30
- Total booked net sales: 630,195.86
- Realized sales: 320,834.34

## Core KPI Summary

- Realized Sales: 320,834.34
- Average Order Value: 4,566.64
- Delivery Rate: 43.5%
- Return + Cancel Rate: 56.5%
- Repeat Customer Rate: 66.7%

## Segmentation Method

Customers were segmented using rule-based RFM-style indicators:

- Order frequency: total number of transactions per customer.
- Value: realized sales from delivered orders.
- Outcome quality: delivery rate and return/cancellation rate.
- Engagement breadth: active months and number of categories purchased.

The resulting segments are:

- Champion Customers: high realized sales, repeat orders, and manageable return/cancel rate.
- Loyal Multi-Buyers: repeat and mid-to-high value customers.
- Growth Prospects: customers with realized sales but lower frequency or value.
- At-Risk / Recovery: customers with high failed-order behavior or no realized sales.

## Segment Performance

| segment            | customers | total_orders | realized_sales | avg_order_value | avg_delivery_rate | avg_return_cancel_rate | avg_lifetime_value | sales_share |
| ------------------ | --------- | ------------ | -------------- | --------------- | ----------------- | ---------------------- | ------------------ | ----------- |
| At-Risk / Recovery | 8         | 72           | 130146.17      | 4483.13         | 0.22              | 0.78                   | 85587.65           | 0.41        |
| Champion Customers | 3         | 36           | 129983.88      | 5574.86         | 0.50              | 0.50                   | 259967.76          | 0.41        |
| Loyal Multi-Buyers | 1         | 15           | 34183.59       | 3375.17         | 0.60              | 0.40                   | 205101.54          | 0.11        |
| Growth Prospects   | 3         | 15           | 26520.70       | 5107.99         | 0.85              | 0.15                   | 32847.67           | 0.08        |

## Key Findings

1. `At-Risk / Recovery` is the highest-value segment with realized sales of 130,146.17.
2. `At-Risk / Recovery` has the highest return/cancel risk at 78.0%.
3. The highest-value customer is `Nikhil Verma` with realized sales of 52,991.10.
4. The strongest month was `2025-02` with realized sales of 95,133.33.

## Monthly Segment Trend

| order_month | segment            | orders | realized_sales | booked_sales |
| ----------- | ------------------ | ------ | -------------- | ------------ |
| 2025-01     | At-Risk / Recovery | 20     | 29096.96       | 63777.43     |
| 2025-01     | Champion Customers | 8      | 2516.36        | 23588.29     |
| 2025-01     | Growth Prospects   | 2      | 0.00           | 6156.82      |
| 2025-01     | Loyal Multi-Buyers | 4      | 12777.43       | 13902.53     |
| 2025-02     | At-Risk / Recovery | 15     | 60605.63       | 102348.64    |
| 2025-02     | Champion Customers | 4      | 31001.06       | 32975.85     |
| 2025-02     | Growth Prospects   | 1      | 0.00           | 9398.70      |
| 2025-02     | Loyal Multi-Buyers | 2      | 3526.64        | 12193.08     |
| 2025-03     | At-Risk / Recovery | 7      | 12713.45       | 27776.15     |
| 2025-03     | Champion Customers | 7      | 45443.31       | 54499.01     |
| 2025-03     | Growth Prospects   | 2      | 0.00           | 11613.89     |
| 2025-03     | Loyal Multi-Buyers | 2      | 711.21         | 2711.16      |
| 2025-04     | At-Risk / Recovery | 8      | 9117.28        | 48917.80     |
| 2025-04     | Champion Customers | 4      | 6000.33        | 16848.98     |
| 2025-04     | Growth Prospects   | 2      | 7485.85        | 7612.53      |
| 2025-04     | Loyal Multi-Buyers | 1      | 3411.39        | 3411.39      |
| 2025-05     | At-Risk / Recovery | 9      | 14180.55       | 38410.38     |
| 2025-05     | Champion Customers | 5      | 5821.61        | 23089.74     |
| 2025-05     | Growth Prospects   | 4      | 14641.40       | 14641.40     |
| 2025-05     | Loyal Multi-Buyers | 2      | 1763.32        | 4582.64      |
| 2025-06     | At-Risk / Recovery | 13     | 4432.30        | 43826.31     |
| 2025-06     | Champion Customers | 8      | 39201.21       | 49692.92     |
| 2025-06     | Growth Prospects   | 4      | 4393.45        | 4393.45      |
| 2025-06     | Loyal Multi-Buyers | 4      | 11993.60       | 13826.77     |

## Category by Segment

| product_category | segment            | orders | realized_sales |
| ---------------- | ------------------ | ------ | -------------- |
| Electronics      | At-Risk / Recovery | 17     | 18757.89       |
| Electronics      | Champion Customers | 9      | 5816.45        |
| Electronics      | Growth Prospects   | 3      | 739.86         |
| Electronics      | Loyal Multi-Buyers | 4      | 16134.05       |
| Home & Kitchen   | At-Risk / Recovery | 16     | 53676.46       |
| Home & Kitchen   | Champion Customers | 10     | 102801.90      |
| Home & Kitchen   | Growth Prospects   | 4      | 13431.12       |
| Home & Kitchen   | Loyal Multi-Buyers | 4      | 11981.70       |
| Sports           | At-Risk / Recovery | 20     | 57419.29       |
| Sports           | Champion Customers | 8      | 8248.14        |
| Sports           | Growth Prospects   | 4      | 10309.44       |
| Sports           | Loyal Multi-Buyers | 3      | 4155.14        |
| Stationery       | At-Risk / Recovery | 19     | 292.53         |
| Stationery       | Champion Customers | 9      | 13117.39       |
| Stationery       | Growth Prospects   | 4      | 2040.28        |
| Stationery       | Loyal Multi-Buyers | 4      | 1912.70        |

## Recommendations

1. Protect the Champion Customers segment with targeted loyalty offers and priority service.
2. Move Loyal Multi-Buyers into Champion behavior by promoting their preferred categories.
3. Use recovery campaigns for At-Risk customers, focusing on delivery experience and cancellation reasons.
4. Track realized sales rather than booked sales as the primary revenue KPI, because returned and cancelled orders reduce actual business value.
5. Use the interactive dashboard to filter by segment, category, channel, status, and month during business reviews.
