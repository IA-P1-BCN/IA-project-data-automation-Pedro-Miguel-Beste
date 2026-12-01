# 06 · Dataset `vendedores.csv`

Consulta: [`../queries/vendedores.sql`](../queries/vendedores.sql)

## Objetivo

Identificar los **vendedores clave** por ingresos, volumen y reputación.

## Grano

- **Una fila = un vendedor.**
- Clave del grano: `seller_id`.
- Fuentes: `order_items`, `sellers`, `orders`, `order_reviews`.

## Columnas esperadas (propuesta)

| Columna | Descripción |
| :--- | :--- |
| `seller_id` | Identificador del vendedor (clave). |
| `estado` | Estado del vendedor. |
| `ciudad` | Ciudad del vendedor. |
| `ingresos` | Suma de precio de los artículos vendidos. |
| `pedidos` | Nº de pedidos del vendedor. |
| `ticket_medio` | Ingreso medio por pedido. |
| `productos` | Nº de productos distintos vendidos. |
| `valoracion_media` | Media de la puntuación de reseñas. |

## KPIs

Ingresos, nº de pedidos, ticket medio, nº de productos, valoración media.

## Validaciones de grano

- [ ] `seller_id` sin nulos.
- [ ] `seller_id` único (sin duplicados).
- [ ] `ingresos` coherente con la suma de `order_items` del vendedor.

## Notas

- **Cuidado con las reseñas:** `order_reviews` puede tener varias filas por pedido y un pedido
  puede tener varios vendedores. Agregar reseñas por pedido **antes** de repartir por vendedor
  para no duplicar ingresos ni penalizar la valoración.
- Agregar `order_items` por `seller_id` antes de cualquier unión 1:1.
