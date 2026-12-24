USE NovaMart_ETL_DB;


USE NovaMart_ETL_DB;

-- 1. Load valid, clean rows from staging into sales
INSERT IGNORE INTO sales (
    order_id, order_date, customer_id, product_id, 
    quantity, unit_price, discount, gross_amount, net_sales, store_id, run_id
)
SELECT 
    s.order_id,
    STR_TO_DATE(s.order_date, '%Y-%m-%d') AS order_date,
    s.customer_id,
    s.product_id,
    CAST(s.quantity AS UNSIGNED) AS quantity,
    CAST(s.unit_price AS DECIMAL(12,2)) AS unit_price,
    CAST(s.discount AS DECIMAL(12,2)) AS discount,
    CAST(s.quantity AS UNSIGNED) * CAST(s.unit_price AS DECIMAL(12,2)) AS gross_amount,
    (CAST(s.quantity AS UNSIGNED) * CAST(s.unit_price AS DECIMAL(12,2))) - CAST(s.discount AS DECIMAL(12,2)) AS net_sales,
    s.store_id,
    'RUN_001' AS run_id
FROM sales_orders_staging s
JOIN customers c ON s.customer_id = c.customer_id
JOIN products p ON s.product_id = p.product_id
JOIN stores st ON s.store_id = st.store_id
WHERE s.order_id IS NOT NULL
  AND s.quantity REGEXP '^[0-9]+$'
  AND CAST(s.quantity AS UNSIGNED) > 0
  AND s.unit_price REGEXP '^[0-9]+(\\.[0-9]+)?$'
  AND CAST(s.unit_price AS DECIMAL(12,2)) > 0
  AND s.discount REGEXP '^[0-9]+(\\.[0-9]+)?$'
  AND CAST(s.discount AS DECIMAL(12,2)) >= 0
  AND STR_TO_DATE(s.order_date, '%Y-%m-%d') IS NOT NULL
  AND CAST(s.discount AS DECIMAL(12,2)) <= (CAST(s.quantity AS UNSIGNED) * CAST(s.unit_price AS DECIMAL(12,2)));

INSERT INTO rejected_records (
    run_id, order_id, order_date, customer_id, product_id, 
    quantity, unit_price, discount, store_id, rejection_reason
)
SELECT 
    'RUN_001', s.order_id, s.order_date, s.customer_id, s.product_id, 
    s.quantity, s.unit_price, s.discount, s.store_id,
    CASE
        WHEN s.quantity NOT REGEXP '^[0-9]+$' OR CAST(s.quantity AS SIGNED) <= 0 THEN 'Invalid Quantity'
        WHEN s.unit_price NOT REGEXP '^[0-9]+(\\.[0-9]+)?$' OR CAST(s.unit_price AS DECIMAL(12,2)) <= 0 THEN 'Invalid Unit Price'
        WHEN s.discount NOT REGEXP '^[0-9]+(\\.[0-9]+)?$' OR CAST(s.discount AS DECIMAL(12,2)) < 0 THEN 'Negative/Invalid Discount'
        WHEN s.order_date NOT REGEXP '^[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$' THEN 'Invalid Order Date'
        WHEN c.customer_id IS NULL THEN 'Missing Customer Reference'
        WHEN p.product_id IS NULL THEN 'Missing Product Reference'
        WHEN st.store_id IS NULL THEN 'Missing Store Reference'
        WHEN CAST(s.discount AS DECIMAL(12,2)) > (CAST(s.quantity AS UNSIGNED) * CAST(s.unit_price AS DECIMAL(12,2))) THEN 'Discount Exceeds Gross Amount'
        ELSE 'Other Validation Error'
    END AS rejection_reason
FROM sales_orders_staging s
LEFT JOIN customers c ON s.customer_id = c.customer_id
LEFT JOIN products p ON s.product_id = p.product_id
LEFT JOIN stores st ON s.store_id = st.store_id
WHERE s.quantity NOT REGEXP '^[0-9]+$'
   OR CAST(s.quantity AS SIGNED) <= 0
   OR s.unit_price NOT REGEXP '^[0-9]+(\\.[0-9]+)?$'
   OR CAST(s.unit_price AS DECIMAL(12,2)) <= 0
   OR s.discount NOT REGEXP '^[0-9]+(\\.[0-9]+)?$'
   OR CAST(s.discount AS DECIMAL(12,2)) < 0
   OR s.order_date NOT REGEXP '^[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$'
   OR c.customer_id IS NULL
   OR p.product_id IS NULL
   OR st.store_id IS NULL
   OR CAST(s.discount AS DECIMAL(12,2)) > (CAST(s.quantity AS UNSIGNED) * CAST(s.unit_price AS DECIMAL(12,2)));

-- 3. Update etl_run_log with the exact counts
UPDATE etl_run_log
SET 
    valid_row_count = (SELECT COUNT(*) FROM sales WHERE run_id = 'RUN_001'),
    rejected_row_count = (SELECT COUNT(*) FROM rejected_records WHERE run_id = 'RUN_001'),
    loaded_row_count = (SELECT COUNT(*) FROM sales WHERE run_id = 'RUN_001')
WHERE run_id = 'RUN_001';


-- Total orders and net sales loaded for a selected run_id
SELECT 
    run_id,
    COUNT(order_id) AS total_orders,
    ROUND(SUM(net_sales), 2) AS total_net_sales
FROM sales
WHERE run_id = 'RUN_001'
GROUP BY run_id;

-- Daily net sales grouped by order_date
SELECT 
    order_date,
    COUNT(order_id) AS daily_orders,
    ROUND(SUM(net_sales), 2) AS daily_net_sales
FROM sales
GROUP BY order_date
ORDER BY order_date;

-- Sales by store and region
SELECT 
    st.store_id,
    st.store_name,
    st.region,
    COUNT(s.order_id) AS total_orders,
    ROUND(SUM(s.net_sales), 2) AS total_net_sales
FROM sales s
JOIN stores st ON s.store_id = st.store_id
GROUP BY st.store_id, st.store_name, st.region
ORDER BY total_net_sales DESC;

-- Sales by product category
SELECT 
    p.category,
    COUNT(s.order_id) AS total_orders,
    SUM(s.quantity) AS total_units_sold,
    ROUND(SUM(s.net_sales), 2) AS total_net_sales
FROM sales s
JOIN products p ON s.product_id = p.product_id
GROUP BY p.category
ORDER BY total_net_sales DESC;

-- Top 5 products by net sales
SELECT 
    p.product_id,
    p.product_name,
    p.category,
    SUM(s.quantity) AS total_units_sold,
    ROUND(SUM(s.net_sales), 2) AS total_net_sales
FROM sales s
JOIN products p ON s.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category
ORDER BY total_net_sales DESC
LIMIT 5;


-- Orders with missing customer, product, or store references
SELECT 
    s.order_id,
    s.customer_id,
    s.product_id,
    s.store_id,
    CASE 
        WHEN c.customer_id IS NULL THEN 'Missing Customer'
        WHEN p.product_id IS NULL THEN 'Missing Product'
        WHEN st.store_id IS NULL THEN 'Missing Store'
    END AS missing_reference
FROM sales s
LEFT JOIN customers c ON s.customer_id = c.customer_id
LEFT JOIN products p ON s.product_id = p.product_id
LEFT JOIN stores st ON s.store_id = st.store_id
WHERE c.customer_id IS NULL 
   OR p.product_id IS NULL 
   OR st.store_id IS NULL;


-- Duplicate order_id values in staging data
SELECT 
    order_id,
    COUNT(*) AS duplicate_count
FROM sales_orders_staging
GROUP BY order_id
HAVING COUNT(*) > 1;

-- Duplicate order_id values in target sales table
SELECT 
    order_id,
    COUNT(*) AS duplicate_count
FROM sales
GROUP BY order_id
HAVING COUNT(*) > 1;

-- Rejected-record count grouped by rejection_reason
SELECT 
    rejection_reason,
    COUNT(*) AS rejected_count
FROM rejected_records
GROUP BY rejection_reason
ORDER BY rejected_count DESC;

-- Pipeline runs grouped by status
SELECT 
    status,
    COUNT(*) AS run_count
FROM etl_run_log
GROUP BY status;

-- Compare source, valid, rejected, and loaded counts for each run_id
SELECT 
    run_id,
    source_row_count,
    valid_row_count,
    rejected_row_count,
    loaded_row_count,
    (source_row_count - (valid_row_count + rejected_row_count)) AS unaccounted_rows,
    status
FROM etl_run_log
ORDER BY start_time DESC;


USE NovaMart_ETL_DB;

INSERT INTO etl_run_log (
    run_id, start_time, end_time, status, 
    source_row_count, valid_row_count, rejected_row_count, loaded_row_count, error_details
)
VALUES (
    'RUN_001',
    NOW(),
    NOW(),
    'success',
    (SELECT COUNT(*) FROM sales_orders_staging),
    (SELECT COUNT(*) FROM sales WHERE run_id = 'RUN_001'),
    (SELECT COUNT(*) FROM rejected_records WHERE run_id = 'RUN_001'),
    (SELECT COUNT(*) FROM sales WHERE run_id = 'RUN_001'),
    NULL
);