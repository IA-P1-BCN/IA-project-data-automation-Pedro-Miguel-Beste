SELECT
    COALESCE(
        ct.product_category_name_english,
        p.product_category_name,
        'Sin categoría'
    ) AS categoria,
    YEAR(o.order_purchase_timestamp) AS anio,
    c.customer_state AS estado,
    SUM(oi.price) AS ingresos,
    COUNT(*) AS unidades_vendidas
FROM order_items AS oi
INNER JOIN orders AS o
    ON o.order_id = oi.order_id
INNER JOIN customers AS c
    ON c.customer_id = o.customer_id
LEFT JOIN products AS p
    ON p.product_id = oi.product_id
LEFT JOIN categoria_traduccion AS ct
    ON ct.product_category_name = p.product_category_name
GROUP BY
    COALESCE(
        ct.product_category_name_english,
        p.product_category_name,
        'Sin categoría'
    ),
    YEAR(o.order_purchase_timestamp),
    c.customer_state
ORDER BY
    categoria,
    anio,
    estado;
