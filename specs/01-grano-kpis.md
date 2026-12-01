# 01 · Grano y KPIs

> ⚠️ **Propuesta pendiente de validar por el equipo.** Los valores marcados como "propuesta"
> deben confirmarse antes de escribir las consultas. Una vez validados, actualizar este archivo,
> el [`README.md`](../README.md) y marcar el ítem en [`../docs/ai-log.md`](../docs/ai-log.md).

## Qué es el grano

El **grano** es qué representa exactamente **una fila** de un dataset. Antes de escribir una
consulta, completa la frase: *"cada fila de mi resultado es un/una ______"*.

**La trampa:** un pedido puede tener varios artículos, varios pagos y varias reseñas. Si se hace
`JOIN` de `orders` con `order_items`, `order_payments` y `order_reviews` sin agregar antes, cada
pedido se repite y la facturación se infla (**~26% en Olist**). Por eso el ETL valida el grano en
cada ejecución (ver `02-etl.md`).

## Grano y KPIs por dataset (propuesta)

| Dataset (`output/`) | Fuente (tablas) | Grano (una fila = …) | Clave del grano | KPIs propuestos |
| :--- | :--- | :--- | :--- | :--- |
| `clientes_actividad.csv` | `orders`, `customers`, `order_payments` | Un cliente único | `customer_unique_id` | Nº de clientes, pedidos por cliente, ticket medio, gasto total, recencia (días desde última compra) |
| `catalogo_productos.csv` | `order_items`, `products`, `categoria_traduccion` | Un producto | `product_id` | Unidades vendidas, ingresos, precio medio, nº de pedidos que lo incluyen |
| `vendedores.csv` | `order_items`, `sellers`, `orders`, `order_reviews` | Un vendedor | `seller_id` | Ingresos, nº de pedidos, ticket medio, nº de productos, valoración media |
| `entregas_retrasos.csv` | `orders` | Un pedido | `order_id` | Tiempo de entrega (días), días de retraso, % de entregas con retraso, % a tiempo |

## Reglas para validar el grano

1. **Sin duplicados** en la clave del grano (`drop_duplicates`/`GROUP BY` correcto).
2. **Sin nulos** en la clave del grano.
3. **Coherencia de facturación:** el total de ingresos de los datasets de pago/artículos debe
   cuadrar con el total de `order_payments` (dentro de una tolerancia acordada).
4. **Recuento esperado:** los conteos deben ser razonables frente a las tablas origen
   (p. ej. `orders` = 99.441).

## Decisiones a confirmar por el equipo

- [ ] Validar el **grano** de cada uno de los 4 datasets.
- [ ] Validar los **KPIs** de cada dataset (y los ≥4 KPIs globales del dashboard).
- [ ] Confirmar la **tolerancia** aceptable en la reconciliación de facturación.
