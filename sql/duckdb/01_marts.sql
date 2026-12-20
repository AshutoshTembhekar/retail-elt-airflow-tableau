CREATE OR REPLACE TABLE stg_sales AS
SELECT
  CAST("Transaction ID" AS INTEGER) AS transaction_id,
  CAST("Date" AS DATE) AS tx_date,
  "Customer ID" AS customer_id,
  "Gender" AS gender,
  CAST("Age" AS INTEGER) AS age,
  "Product Category" AS product_category,
  CAST("Quantity" AS INTEGER) AS quantity,
  CAST("Price per Unit" AS DOUBLE) AS price_per_unit,
  CAST("Total Amount" AS DOUBLE) AS total_amount,
  DATE_TRUNC('month', CAST("Date" AS DATE)) AS month_start,
  CASE
    WHEN CAST("Age" AS INTEGER) < 30 THEN '18-29'
    WHEN CAST("Age" AS INTEGER) < 45 THEN '30-44'
    ELSE '45-64'
  END AS age_band,
  CASE
    WHEN CAST("Total Amount" AS DOUBLE) >= quantile_cont(CAST("Total Amount" AS DOUBLE), 0.75) OVER ()
      THEN 1
    ELSE 0
  END AS high_value_basket
FROM raw_retail_sales;

CREATE OR REPLACE TABLE mart_category_month AS
SELECT
  month_start,
  product_category,
  COUNT(*) AS transactions,
  SUM(total_amount) AS revenue,
  MEDIAN(total_amount) AS median_order_value,
  ROUND(AVG(quantity), 2) AS avg_quantity
FROM stg_sales
GROUP BY 1, 2
ORDER BY 1, 2;