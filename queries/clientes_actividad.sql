WITH pagos_por_pedido AS (
    SELECT order_id, SUM(payment_value) AS total_pagado
    FROM order_payments
    GROUP BY order_id
),
pedidos_cliente AS (
    SELECT
        o.order_id,
        c.customer_unique_id,
        c.customer_state,
        c.customer_city,
        o.order_purchase_timestamp,
        COALESCE(p.total_pagado, 0) AS total_pagado
    FROM orders AS o
    INNER JOIN customers AS c
        ON c.customer_id = o.customer_id
    LEFT JOIN pagos_por_pedido AS p
        ON p.order_id = o.order_id
),
clientes_metricas AS (
    SELECT
        customer_unique_id,
        customer_state,
        customer_city,
        COUNT(*) OVER w AS pedidos,
        SUM(total_pagado) OVER w AS gasto_total,
        MIN(order_purchase_timestamp) OVER w AS primera_compra,
        MAX(order_purchase_timestamp) OVER w AS ultima_compra,
        ROW_NUMBER() OVER (
            PARTITION BY customer_unique_id
            ORDER BY order_purchase_timestamp DESC, order_id DESC
        ) AS rn
    FROM pedidos_cliente
    WINDOW w AS (PARTITION BY customer_unique_id)
)
SELECT
    customer_unique_id,
    pedidos,
    gasto_total,
    gasto_total / NULLIF(pedidos, 0) AS ticket_medio,
    DATE(primera_compra) AS primera_compra,
    DATE(ultima_compra) AS ultima_compra,
    DATEDIFF(MAX(ultima_compra) OVER (), ultima_compra) AS recencia_dias,
    customer_state AS estado,
    customer_city AS ciudad
FROM clientes_metricas
WHERE rn = 1
ORDER BY customer_unique_id;
