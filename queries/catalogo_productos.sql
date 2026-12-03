WITH ventas_producto AS (
    SELECT
        oi.product_id,
        COUNT(*) AS unidades_vendidas,
        SUM(oi.price) AS ingresos,
        COUNT(DISTINCT oi.order_id) AS pedidos
    FROM order_items AS oi
    GROUP BY oi.product_id
)
SELECT
    vp.product_id,
    COALESCE(ct.product_category_name_english, p.product_category_name) AS categoria,
    vp.unidades_vendidas,
    vp.ingresos,
    vp.ingresos / NULLIF(vp.unidades_vendidas, 0) AS precio_medio,
    vp.pedidos
FROM ventas_producto AS vp
INNER JOIN products AS p
    ON p.product_id = vp.product_id
LEFT JOIN categoria_traduccion AS ct
    ON ct.product_category_name = p.product_category_name
ORDER BY vp.product_id;
