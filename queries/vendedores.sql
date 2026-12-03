WITH ventas_vendedor AS (
    SELECT
        oi.seller_id,
        SUM(oi.price) AS ingresos,
        COUNT(DISTINCT oi.order_id) AS pedidos,
        COUNT(DISTINCT oi.product_id) AS productos
    FROM order_items AS oi
    GROUP BY oi.seller_id
),
notas_por_pedido AS (
    SELECT
        order_id,
        AVG(review_score) AS nota_pedido
    FROM order_reviews
    GROUP BY order_id
),
vendedores_por_pedido AS (
    SELECT DISTINCT
        seller_id,
        order_id
    FROM order_items
),
valoraciones_vendedor AS (
    SELECT
        vp.seller_id,
        AVG(n.nota_pedido) AS valoracion_media
    FROM vendedores_por_pedido AS vp
    LEFT JOIN notas_por_pedido AS n
        ON n.order_id = vp.order_id
    GROUP BY vp.seller_id
)
SELECT
    vv.seller_id,
    s.seller_state AS estado,
    s.seller_city AS ciudad,
    vv.ingresos,
    vv.pedidos,
    vv.ingresos / NULLIF(vv.pedidos, 0) AS ticket_medio,
    vv.productos,
    val.valoracion_media
FROM ventas_vendedor AS vv
INNER JOIN sellers AS s
    ON s.seller_id = vv.seller_id
LEFT JOIN valoraciones_vendedor AS val
    ON val.seller_id = vv.seller_id
ORDER BY vv.seller_id;
