USE shopsphere_ecommerce_db;


SET @run_id = 1;

SELECT
    run_id,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(quantity * unit_price - discount), 2)
        AS total_net_sales
FROM target_sales
WHERE run_id = @run_id
GROUP BY run_id;


SELECT
    s.store_id,
    s.store_name,
    s.region,
    ROUND(
        SUM(t.quantity * t.unit_price - t.discount), 2
    ) AS net_sales
FROM target_sales t
JOIN stores s
    ON t.store_id = s.store_id
GROUP BY
    s.store_id,
    s.store_name,
    s.region
ORDER BY net_sales DESC;

SELECT
    p.category,
    ROUND(
        SUM(t.quantity * t.unit_price - t.discount), 2
    ) AS net_sales
FROM target_sales t
JOIN products p
    ON t.product_id = p.product_id
GROUP BY p.category
ORDER BY net_sales DESC;


SELECT
    p.product_id,
    p.product_name,
    ROUND(
        SUM(t.quantity * t.unit_price - t.discount), 2
    ) AS net_sales
FROM target_sales t
JOIN products p
    ON t.product_id = p.product_id
GROUP BY
    p.product_id,
    p.product_name
ORDER BY net_sales DESC
LIMIT 5;


SELECT
    st.order_id,
    st.customer_id,
    st.product_id,
    st.store_id
FROM staging_sales st

LEFT JOIN customers c
    ON st.customer_id = c.customer_id

LEFT JOIN products p
    ON st.product_id = p.product_id

LEFT JOIN stores s
    ON st.store_id = s.store_id

WHERE c.customer_id IS NULL
   OR p.product_id IS NULL
   OR s.store_id IS NULL;
   
   
   SELECT
    'Staging' AS table_name,
    order_id,
    COUNT(*) AS duplicate_count
FROM staging_sales
GROUP BY order_id
HAVING COUNT(*) > 1

UNION ALL

SELECT
    'Target' AS table_name,
    order_id,
    COUNT(*) AS duplicate_count
FROM target_sales
GROUP BY order_id
HAVING COUNT(*) > 1;


SELECT
    rejection_reason,
    COUNT(*) AS rejected_count
FROM rejected_records
GROUP BY rejection_reason
ORDER BY rejected_count DESC;

SELECT
    status,
    COUNT(*) AS total_runs
FROM pipeline_runs
GROUP BY status
ORDER BY total_runs DESC;

SELECT
    run_id,
    source_count,
    valid_count,
    rejected_count,
    loaded_count,

    source_count - valid_count - rejected_count
        AS validation_difference,

    valid_count - loaded_count
        AS loading_difference

FROM pipeline_runs
ORDER BY run_id;



















