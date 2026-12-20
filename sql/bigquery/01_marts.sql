CREATE OR REPLACE TABLE `your_project.retail_analytics.stg_sales` AS
SELECT
  CAST(`Transaction ID` AS INT64) AS transaction_id,
  CAST(`Date` AS DATE) AS tx_date,
  `Customer ID` AS customer_id,
  `Gender` AS gender,
  CAST(`Age` AS INT64) AS age,
  `Product Category` AS product_category,
  CAST(`Quantity` AS INT64) AS quantity,
  CAST(`Price per Unit` AS FLOAT64) AS price_per_unit,
  CAST(`Total Amount` AS FLOAT64) AS total_amount,
  DATE_TRUNC(CAST(`Date` AS DATE), MONTH) AS month_start,
  CASE
    WHEN CAST(`Age` AS INT64) < 30 THEN '18-29'
    WHEN CAST(`Age` AS INT64) < 45 THEN '30-44'
    ELSE '45-64'
  END AS age_band
FROM `your_project.retail_analytics.raw_retail_sales`;

CREATE OR REPLACE TABLE `your_project.retail_analytics.mart_category_month` AS
SELECT
  month_start,
  product_category,
  COUNT(*) AS transactions,
  SUM(total_amount) AS revenue,
  APPROX_QUANTILES(total_amount, 2)[OFFSET(1)] AS median_order_value,
  AVG(quantity) AS avg_quantity
FROM `your_project.retail_analytics.stg_sales`
GROUP BY 1, 2
ORDER BY 1, 2;