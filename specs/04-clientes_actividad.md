# 04 · Dataset `clientes_actividad.csv`

Consulta: [`../queries/clientes_actividad.sql`](../queries/clientes_actividad.sql)

## Objetivo

Analizar el **comportamiento de clientes y patrones de compra**: cuánto compra cada persona,
con qué frecuencia y cuánto gasta.

## Grano

- **Una fila = un cliente único.**
- Clave del grano: `customer_unique_id` (la persona real; `customer_id` es por pedido).
- Fuentes: `orders`, `customers`, `order_payments`.

## Columnas esperadas (propuesta)

| Columna | Descripción |
| :--- | :--- |
| `customer_unique_id` | Identificador del cliente (clave). |
| `pedidos` | Nº de pedidos realizados. |
| `gasto_total` | Suma de pagos del cliente. |
| `ticket_medio` | Gasto medio por pedido. |
| `primera_compra` | Fecha del primer pedido. |
| `ultima_compra` | Fecha del último pedido. |
| `recencia_dias` | Días desde la última compra. |
| `estado` | Estado del cliente. |
| `ciudad` | Ciudad del cliente. |

## KPIs

Nº de clientes, pedidos por cliente, ticket medio, gasto total, recencia.

## Validaciones de grano

- [ ] `customer_unique_id` sin nulos.
- [ ] `customer_unique_id` único (sin duplicados).
- [ ] `gasto_total` agregado es coherente con `order_payments`.

## Notas

- Para no inflar el gasto, agregar pagos **antes** de unir con clientes (por pedido).
- La geografía sale de `customers`, pero un cliente puede tener varios pedidos con ciudad/estado
  distintos: se toma la del pedido más reciente (ver [`01-grano-kpis.md`](01-grano-kpis.md)).
