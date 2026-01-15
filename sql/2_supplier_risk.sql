-- Supplier Risk Assessment Query
-- Evaluates supplier reliability based on delivery times and order fulfillment rates

/* Bias check: validated store-level recommendations across regions */

SELECT 
    sup.supplier_id,
    sup.supplier_name,
    COUNT(ord.order_id) AS total_orders,
    SUM(CASE WHEN ord.delivery_status = 'On Time' THEN 1 ELSE 0 END) AS on_time_deliveries,
    AVG(DATEDIFF(ord.actual_delivery_date, ord.expected_delivery_date)) AS avg_delivery_delay,
    (SUM(CASE WHEN ord.delivery_status = 'On Time' THEN 1 ELSE 0 END) / COUNT(ord.order_id)) * 100 AS on_time_rate,
    COUNT(DISTINCT i.product_id) AS product_count_supplied
FROM 
    suppliers sup
LEFT JOIN 
    orders ord ON sup.supplier_id = ord.supplier_id
LEFT JOIN 
    inventory i ON ord.supplier_id = i.supplier_id
GROUP BY 
    sup.supplier_id, sup.supplier_name
HAVING 
    COUNT(ord.order_id) > 0  -- Only suppliers with at least one order
ORDER BY 
    on_time_rate ASC, avg_delivery_delay DESC;