WITH pagos_por_pedido AS (
    SELECT
        order_id,
        SUM(payment_value) AS total_pagado
    FROM order_payments
    GROUP BY order_id
)
SELECT
    o.order_id,
    c.customer_state AS estado,
    o.order_status,
    p.total_pagado,
    DATE(o.order_purchase_timestamp) AS fecha_compra,
    DATE(o.order_delivered_customer_date) AS fecha_entrega,
    DATE(o.order_estimated_delivery_date) AS fecha_estimada,
    CASE
        WHEN o.order_status = 'delivered'
             AND o.order_delivered_customer_date IS NOT NULL
             AND o.order_purchase_timestamp IS NOT NULL
        THEN DATEDIFF(o.order_delivered_customer_date, o.order_purchase_timestamp)
    END AS dias_entrega,
    CASE
        WHEN o.order_status = 'delivered'
             AND o.order_delivered_customer_date IS NOT NULL
             AND o.order_estimated_delivery_date IS NOT NULL
        THEN DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date)
    END AS dias_retraso,
    CASE
        WHEN o.order_status = 'delivered'
             AND o.order_delivered_customer_date IS NOT NULL
             AND o.order_estimated_delivery_date IS NOT NULL
        THEN (DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date) > 0)
    END AS con_retraso
FROM orders AS o
INNER JOIN customers AS c
    ON c.customer_id = o.customer_id
LEFT JOIN pagos_por_pedido AS p
    ON p.order_id = o.order_id
ORDER BY o.order_id;
