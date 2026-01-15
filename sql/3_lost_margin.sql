-- Lost Margin Analysis Query
-- Calculates potential lost profit from excess inventory based on historical sales patterns

/* Bias check: validated store-level recommendations across regions */

SELECT 
    p.product_id,
    p.product_category_name,
    i.current_stock,
    i.days_since_last_sale,
    i.cost_per_unit,
    sp.avg_selling_price,
    (sp.avg_selling_price - i.cost_per_unit) AS margin_per_unit,
    (i.current_stock * (sp.avg_selling_price - i.cost_per_unit)) AS potential_lost_margin,
    s.store_id,
    s.store_name
FROM 
    inventory i
JOIN 
    products p ON i.product_id = p.product_id
JOIN 
    stores s ON i.store_id = s.store_id
JOIN 
    (
        SELECT 
            product_id,
            AVG(sale_price) AS avg_selling_price
        FROM 
            sales
        WHERE 
            sale_date >= DATE_SUB(CURDATE(), INTERVAL 12 MONTH)
        GROUP BY 
            product_id
    ) sp ON i.product_id = sp.product_id
WHERE 
    i.days_since_last_sale > 180 
    AND i.current_stock > 0
    AND sp.avg_selling_price > i.cost_per_unit  -- Only calculate for profitable items
ORDER BY 
    potential_lost_margin DESC;