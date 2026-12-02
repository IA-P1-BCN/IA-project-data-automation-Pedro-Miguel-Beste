# 07 · Dataset `entregas_retrasos.csv`

Consulta: [`../queries/entregas_retrasos.sql`](../queries/entregas_retrasos.sql)

## Objetivo

Analizar los **tiempos de entrega y los retrasos**: cuánto tarda cada pedido y si llegó a tiempo.

## Grano

- **Una fila = un pedido.**
- Clave del grano: `order_id`.
- Fuente: `orders` (fechas de compra, aprobación, envío, entrega real y estimada).

## Columnas esperadas (propuesta)

| Columna | Descripción |
| :--- | :--- |
| `order_id` | Identificador del pedido (clave). |
| `estado` | Estado del pedido y del cliente (según diseño). |
| `fecha_compra` | Fecha de compra. |
| `fecha_entrega` | Fecha real de entrega. |
| `fecha_estimada` | Fecha estimada de entrega. |
| `dias_entrega` | Días entre compra y entrega real. |
| `dias_retraso` | Días de retraso (entrega real − estimada). |
| `con_retraso` | Booleano/flag: llegó tarde sí/no. |

## KPIs

Tiempo de entrega (días), días de retraso, % de entregas con retraso, % a tiempo.

## Validaciones de grano

- [ ] `order_id` sin nulos.
- [ ] `order_id` único (sin duplicados).
- [ ] Pedidos sin fecha de entrega (aún no entregados) tratados explícitamente.

## Notas

- `orders` ya está a grano pedido: **no** unir con `order_items` ni `order_reviews` en el mismo
  dataset sin agregar antes.
- Los pedidos no entregados se incluyen con `dias_entrega`, `dias_retraso` y `con_retraso` nulos
  (decisión en [`01-grano-kpis.md`](01-grano-kpis.md)).
