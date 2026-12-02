# 01 · Grano y KPIs

> **Estado:** definido por el equipo (issue #6). Este archivo es la **fuente única de verdad** del
> grano: las consultas de `queries/` y las validaciones del ETL ([`02-etl.md`](02-etl.md)) se
> escriben contra esta tabla. Si el diseño cambia, se actualiza aquí, en el
> [`README.md`](../README.md) y en el spec del dataset afectado.

## Qué es el grano

El **grano** es qué representa exactamente **una fila** de un dataset. Antes de escribir una
consulta, completa la frase: *"cada fila de mi resultado es un/una ______"*.

**La trampa:** un pedido puede tener varios artículos, varios pagos y varias reseñas. Si se hace
`JOIN` de `orders` con `order_items`, `order_payments` y `order_reviews` sin agregar antes, cada
pedido se repite y la facturación se infla (**~26 % en Olist**). Por eso el ETL valida el grano en
cada ejecución (ver [`02-etl.md`](02-etl.md)).

## Grano y clave del grano

| Dataset (`output/`) | Fuente (tablas) | Una fila = | Clave del grano | Filas esperadas (validación) |
| :--- | :--- | :--- | :--- | :--- |
| `clientes_actividad.csv` | `customers`, `orders`, `order_payments` | Un cliente único (la persona) | `customer_unique_id` | `COUNT(DISTINCT customer_unique_id)` de `customers` |
| `catalogo_productos.csv` | `order_items`, `products`, `categoria_traduccion` | Un producto vendido | `product_id` | `COUNT(DISTINCT product_id)` de `order_items` |
| `vendedores.csv` | `order_items`, `sellers`, `orders`, `order_reviews` | Un vendedor con ventas | `seller_id` | `COUNT(DISTINCT seller_id)` de `order_items` |
| `entregas_retrasos.csv` | `orders` | Un pedido | `order_id` | `COUNT(*)` de `orders` (99.441) |

> La clave del grano es **única y no nula** en su dataset. Es la columna contra la que el ETL
> comprueba duplicados y nulos en cada ejecución.

## KPIs por dataset

| Dataset | KPIs |
| :--- | :--- |
| `clientes_actividad.csv` | Nº de clientes, pedidos por cliente, ticket medio, gasto total, recencia (días desde la última compra) |
| `catalogo_productos.csv` | Unidades vendidas, ingresos, precio medio, nº de pedidos que incluyen el producto |
| `vendedores.csv` | Ingresos, nº de pedidos, ticket medio, nº de productos distintos, valoración media |
| `entregas_retrasos.csv` | Tiempo de entrega (días), días de retraso, % de entregas con retraso, % a tiempo |

## Reglas de validación (en cada ejecución del ETL)

1. **Clave no nula:** la clave del grano no puede tener valores nulos.
2. **Clave única:** no puede haber duplicados en la clave del grano.
3. **Recuento esperado:** el número de filas coincide con la consulta de referencia de la tabla
   anterior. Si no coincide, hay un `JOIN` mal agregado o un filtro inesperado.
4. **Facturación coherente:** los importes cuadran con su tabla de origen (ver tabla siguiente).

### Qué se compara en cada dataset

| Dataset | Comprobación | Tolerancia |
| :--- | :--- | :--- |
| `clientes_actividad.csv` | `SUM(gasto_total)` = `SUM(order_payments.payment_value)` | 0,01 BRL |
| `catalogo_productos.csv` | `SUM(ingresos)` = `SUM(order_items.price)` | 0,01 BRL |
| `vendedores.csv` | `SUM(ingresos)` = `SUM(order_items.price)` | 0,01 BRL |
| `entregas_retrasos.csv` | No aplica: el dataset no tiene importes. | — |

> ⚠️ **No comparar `gasto_total` con `ingresos`.** `order_payments.payment_value` **incluye el
> flete** y `order_items.price` **no**. Son magnitudes distintas a propósito: el cliente paga
> precio + flete; el producto y el vendedor ingresan solo el precio. Cada una se reconcilia contra
> su propia tabla, nunca entre sí.

## Decisiones que protegen el grano

### `clientes_actividad.csv`

- **`customer_id` no es la persona:** hay un `customer_id` por pedido. La persona real es
  `customer_unique_id`, así que se agrega por esa columna.
- **Geografía:** un mismo `customer_unique_id` puede tener varios `customer_id` con ciudad y estado
  distintos. Se toma la del **pedido más reciente** (desempate por `order_id`) para que el resultado
  sea determinista y el ETL idempotente.
- **Pagos:** se agregan **por pedido** y después por cliente. Nunca se unen pagos con artículos en
  la misma consulta.

### `catalogo_productos.csv`

- **Solo productos vendidos:** `INNER JOIN` con `order_items`. Este dataset mide **ventas, no
  inventario**: un producto de `products` que nunca se vendió no aparece (si algún día se quiere
  analizar stock muerto, sería un `LEFT JOIN` con ceros y un cambio documentado).
- **`pedidos` = `COUNT(DISTINCT order_id)`**, no número de líneas de pedido.
- **`ingresos` = `price`, sin flete.** El flete no es ingreso del producto.
- **Categoría:** `LEFT JOIN` con `categoria_traduccion`; si no hay traducción se conserva el nombre
  en portugués (no se descarta el producto).

### `vendedores.csv`

- **Pedidos distintos:** un pedido puede tener varios artículos del mismo vendedor; se cuenta
  `COUNT(DISTINCT order_id)`, no el número de líneas.
- **Reseñas:** `order_reviews` puede tener varias filas por pedido. Se agrega a **una nota por
  pedido** (media) antes de asignarla al vendedor.
- **Una fila por `(seller_id, order_id)` antes de promediar:** si no se deduplica, un pedido con 3
  artículos del mismo vendedor pesaría el triple en `valoracion_media`.
- **Pedido con varios vendedores:** la nota del pedido se asigna a cada vendedor implicado. Es una
  aproximación documentada: la reseña es del pedido, no del vendedor, así que puede reflejar el
  producto de otro vendedor del mismo pedido.
- **`ingresos` = `price`, sin flete.**

### `entregas_retrasos.csv`

- **`orders` ya está a grano pedido:** no se une con `order_items` ni con `order_reviews`.
- **Se incluyen los 99.441 pedidos**, pero `dias_entrega`, `dias_retraso` y `con_retraso` solo
  tienen valor cuando el pedido está `delivered` y tiene las dos fechas.
- **`con_retraso` es booleano anulable:** `NULL` significa "no aplica" (pedido no entregado). Así un
  pedido sin entrega no se cuenta por error como "a tiempo".
- **Definiciones:** `dias_entrega` y `dias_retraso` en **días naturales** (`DATEDIFF`);
  `con_retraso = 1` solo si `dias_retraso > 0` (entregar el mismo día estimado **no** es retraso).

## Validación del equipo

Definido en el issue **#6**. La validación es la **aprobación de la PR** por el miembro del equipo
que no la abrió, según [`../AGENTS.md`](../AGENTS.md) (sección 9).
