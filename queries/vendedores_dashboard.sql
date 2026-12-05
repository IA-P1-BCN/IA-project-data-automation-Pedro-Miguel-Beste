SELECT
    oi.seller_id,
    YEAR(o.order_purchase_timestamp) AS anio,
    c.customer_state AS estado,
    SUM(oi.price) AS ingresos
FROM order_items AS oi
INNER JOIN orders AS o
    ON o.order_id = oi.order_id
INNER JOIN customers AS c
    ON c.customer_id = o.customer_id
GROUP BY
    oi.seller_id,
    YEAR(o.order_purchase_timestamp),
    c.customer_state
ORDER BY
    oi.seller_id,
    anio,
    estado;
