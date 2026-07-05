# Task 3 Core KPI Definitions

| KPI                  | Formula                                             | Current Value | Business Rationale                                                                                   |
| -------------------- | --------------------------------------------------- | ------------- | ---------------------------------------------------------------------------------------------------- |
| Realized Sales       | SUM(net_sales where order_status = Delivered)       | 320,834.34    | Shows revenue that actually converted into completed sales, excluding returned and cancelled orders. |
| Average Order Value  | AVG(net_sales)                                      | 4,566.64      | Tracks average transaction size and helps compare high-value vs low-value customer behavior.         |
| Delivery Rate        | Delivered Orders / Total Orders                     | 43.5%         | Measures fulfillment success and highlights operational health.                                      |
| Return + Cancel Rate | (Returned Orders + Cancelled Orders) / Total Orders | 56.5%         | Shows the share of orders that failed to become realized revenue.                                    |
| Repeat Customer Rate | Customers with 2+ Orders / Total Customers          | 66.7%         | Indicates whether customers are coming back and supports retention analysis.                         |
