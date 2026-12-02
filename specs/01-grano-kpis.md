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

## Cuatro KPIs de cabecera del dashboard

| KPI | Fórmula | Origen en MySQL |
| :--- | :--- | :--- |
| Pedidos realizados | Contar los `order_id` distintos de todos los pedidos, incluidos los cancelados. | `orders.order_id` |
| Facturación total (R$) | Sumar los pagos registrados de los pedidos con `order_status = 'delivered'`. | `orders.order_status`, `order_payments.payment_value` |
| Ticket medio (R$) | Dividir esa facturación entre el número de pedidos entregados con al menos un importe de pago registrado. | `orders.order_id`, `orders.order_status`, `order_payments.payment_value` |
| Entregas con retraso (%) | Dividir el número de pedidos entregados cuya fecha real es posterior a la estimada entre el número de pedidos entregados con ambas fechas, y multiplicar por 100. Comparar por día de calendario. Una entrega en la fecha estimada cuenta como puntual. | `orders.order_status`, `orders.order_delivered_customer_date`, `orders.order_estimated_delivery_date` |

El ETL suma los pagos por `order_id` antes de unirlos a los pedidos. El dashboard calcula
los cuatro KPIs desde [`entregas_retrasos.csv`](07-entregas_retrasos.md), que conserva una fila
por pedido. Los filtros de año y estado se aplican antes del cálculo y se basan en la fecha
de compra y el estado brasileño del cliente.

Con un conjunto filtrado vacío, los pedidos y la facturación muestran cero. Si el denominador
del ticket medio o del porcentaje de retrasos es cero, el dashboard muestra «Sin datos».

## Reglas para validar el grano

1. **Sin duplicados** en la clave del grano (`drop_duplicates`/`GROUP BY` correcto).
2. **Sin nulos** en la clave del grano.
3. **Coherencia de facturación:** el total de ingresos de los datasets de pago/artículos debe
   cuadrar con el total de `order_payments` (dentro de una tolerancia acordada).
4. **Recuento esperado:** los conteos deben ser razonables frente a las tablas origen
   (p. ej. `orders` = 99.441).

## Decisiones a confirmar por el equipo

- [ ] Validar el **grano** de cada uno de los 4 datasets.
- [ ] Validar los **KPIs** de cada dataset.
- [ ] Confirmar la **tolerancia** aceptable en la reconciliación de facturación.
