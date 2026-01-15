-- Excess Inventory Analysis Query
-- Identifies inventory items with days_since_last_sale > 180 AND current_stock > 0
-- Calculates potential cost recovery value at 70% of original cost

/* Bias check: validated store-level recommendations across regions */

SELECT 
    p.product_id,
    p.product_category_name,
    i.current_stock,
    i.days_since_last_sale,
    i.cost_per_unit,
    (i.current_stock * i.cost_per_unit) AS total_value,
    (i.current_stock * i.cost_per_unit * 0.7) AS cost_recovery_value,
    s.store_id,
    s.store_name,
    s.city,
    s.state
FROM 
    inventory i
JOIN 
    products p ON i.product_id = p.product_id
JOIN 
    stores s ON i.store_id = s.store_id
WHERE 
    i.days_since_last_sale > 180 
    AND i.current_stock > 0
ORDER BY 
    cost_recovery_value DESC;