# 07 · Dataset `entregas_retrasos.csv`

Consulta: [`../queries/entregas_retrasos.sql`](../queries/entregas_retrasos.sql)

## Objetivo

Analizar los **tiempos de entrega y los retrasos**: cuánto tarda cada pedido y si llegó a tiempo.

## Grano

- **Una fila = un pedido.**
- Clave del grano: `order_id`.
- Fuente: `orders`, `order_payments` agregada por pedido y `customers` para el estado brasileño.

## Columnas esperadas (propuesta)

| Columna | Descripción |
| :--- | :--- |
| `order_id` | Identificador del pedido (clave). |
| `estado` | Estado brasileño del cliente (`customers.customer_state`). |
| `order_status` | Estado del pedido en `orders`. |
| `total_pagado` | Suma de `order_payments.payment_value` por pedido en R$. Nulo si el pedido carece de importes registrados. |
| `fecha_compra` | Fecha de compra. |
| `fecha_entrega` | Fecha real de entrega. |
| `fecha_estimada` | Fecha estimada de entrega. |
| `dias_entrega` | Días entre compra y entrega real. |
| `dias_retraso` | Días de retraso (entrega real − estimada). |
| `con_retraso` | Verdadero si la entrega real fue en un día posterior al estimado. Nulo para pedidos sin estado `delivered` o sin alguna de las dos fechas. |

## KPIs

Tiempo de entrega (días), días de retraso, % de entregas con retraso, % a tiempo.

## Validaciones de grano

- [ ] `order_id` sin nulos.
- [ ] `order_id` único (sin duplicados).
- [ ] Pedidos sin fecha de entrega (aún no entregados) tratados explícitamente.

## Notas

- `orders` ya está a grano pedido: **no** unir con `order_items` ni `order_reviews` en el mismo
  dataset sin agregar antes.
- Conservar todos los pedidos para el KPI «Pedidos realizados», incluidos los cancelados.
  Unir los pagos agregados mediante `LEFT JOIN` para conservar también los pedidos sin pagos.
- Los pedidos no entregados se incluyen con `dias_entrega`, `dias_retraso` y `con_retraso` nulos
  (decisión en [`01-grano-kpis.md`](01-grano-kpis.md)).
