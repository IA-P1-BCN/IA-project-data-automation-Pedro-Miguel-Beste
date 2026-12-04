# 08 · Contrato CSV (ETL → dashboard)

> **Estado:** contrato propuesto para la issue **#8**. Es la **fuente única de verdad** de las
> columnas, tipos y nulabilidad de los `output/*.csv` que el ETL entrega al dashboard.
> Si cambia una columna o un tipo, se actualiza **aquí** y en el spec del dataset afectado.

El dashboard **solo** lee `output/*.csv`; nunca consulta MySQL. Este documento es el acuerdo
entre el ETL (productor) y el dashboard (consumidor): qué columnas existen, de qué tipo y cuáles
pueden ser nulas. El grano y las claves están en [`01-grano-kpis.md`](01-grano-kpis.md); las
reglas de validación, en [`02-etl.md`](02-etl.md).

## Resumen

| Dataset (`output/`) | Una fila = | Clave del grano | Columnas |
| :--- | :--- | :--- | :---: |
| `clientes_actividad.csv` | Un cliente único | `customer_unique_id` | 9 |
| `catalogo_productos.csv` | Un producto vendido | `product_id` | 6 |
| `vendedores.csv` | Un vendedor con ventas | `seller_id` | 8 |
| `entregas_retrasos.csv` | Un pedido | `order_id` | 10 |
| `vendedores_dashboard.csv` | Un vendedor por año y estado del cliente | `(seller_id, anio, estado)` | 4 |
| `categorias_dashboard.csv` | Una categoría por año y estado del cliente | `(categoria, anio, estado)` | 5 |

## Convenciones de los CSV

| Aspecto | Regla |
| :--- | :--- |
| Archivo | `output/<dataset>.csv`, uno por dataset. |
| Codificación | **UTF-8 sin BOM**. |
| Separador | coma (`,`). |
| Cabecera | primera fila con los nombres de columna. |
| Decimales | punto (`.`) como separador decimal; **sin** separador de miles. |
| Fechas | `YYYY-MM-DD` (ISO 8601, granularidad de día). |
| Booleanos | `0` / `1`; nulo = campo vacío. |
| Nulos | campo vacío. |
| Orden de filas | el ETL exporta **ordenado por la clave del grano** (determinista). El dashboard no debe depender de otro orden. |
| Orden de columnas | el de la tabla de cada dataset en este documento. El ETL exporta en ese orden; el dashboard lee **por nombre**, no por posición. |

### Tipos (pandas)

Los CSV no llevan tipos; este es el acuerdo de cómo los interpreta el dashboard al leerlos.

| Tipo en el contrato | dtype pandas | Notas |
| :--- | :--- | :--- |
| `string` | `string` (o `object`) | Texto UTF-8. |
| `int64` | `int64` | Entero **no** nulo. |
| `Int64` | `Int64` (nullable) | Entero que puede ser nulo. |
| `float64` | `float64` | Decimal (R$); puede ser nulo si la columna lo permite. |
| `date` | `datetime64[ns]` | Leer con `pd.to_datetime(...)`. |
| `boolean` | `boolean` (nullable) | `0`/`1`; nulo = vacío. |

### Estados vacíos: dos casos distintos

Hay que separar dos situaciones, porque no significan lo mismo:

1. **Dataset vacío (el CSV existe pero tiene 0 filas).** No hay datos que analizar: el dashboard
   muestra **«Sin datos»** en todos los KPIs y gráficos. El ETL **siempre** escribe la fila de
   cabecera, aunque el dataset tenga 0 filas, para que el dashboard pueda cargarlo sin errores.
2. **Filtro sin resultados (el dataset tiene filas, pero el filtro deja 0).** Sí hay datos; el
   filtro solo los excluye todos. El comportamiento coincide con
   [`01-grano-kpis.md`](01-grano-kpis.md):
   - **Pedidos realizados** y **facturación total**: `0` (recuento/suma de un conjunto vacío).
   - **Ticket medio** y **% de entregas con retraso**: **«Sin datos»** (denominador 0).
   - **Gráficos**: «Sin datos» (no hay puntos que dibujar).

## 1. `clientes_actividad.csv`

- **Grano:** una fila = un cliente único. **Clave:** `customer_unique_id`.
- **Filas esperadas:** `COUNT(DISTINCT customer_unique_id)` de `customers`.

| Columna | Tipo | ¿Nulo? | Descripción | Origen |
| :--- | :--- | :--- | :--- | :--- |
| `customer_unique_id` | `string` | No (clave) | Identificador único del cliente (la persona). | `customers.customer_unique_id` |
| `pedidos` | `int64` | No (≥1) | Nº de pedidos del cliente. | `COUNT(DISTINCT orders.order_id)` |
| `gasto_total` | `float64` | No (≥0) | Suma de pagos del cliente, **con flete** (R$). | `SUM(order_payments.payment_value)` |
| `ticket_medio` | `float64` | No (≥0) | `gasto_total / pedidos` (R$). | derivada |
| `primera_compra` | `date` | No | Fecha del primer pedido. | `MIN(orders.order_purchase_timestamp)` |
| `ultima_compra` | `date` | No | Fecha del último pedido. | `MAX(orders.order_purchase_timestamp)` |
| `recencia_dias` | `int64` | No (≥0) | Días desde `ultima_compra` hasta la fecha de referencia. | derivada (ver «Decisiones a confirmar») |
| `estado` | `string` | Sí | Estado brasileño del cliente (del pedido más reciente). | `customers.customer_state` |
| `ciudad` | `string` | Sí | Ciudad del cliente (del pedido más reciente). | `customers.customer_city` |

> `gasto_total` **incluye flete** (lo que paga el cliente). No se compara con `ingresos` de los
> otros datasets, que **no** incluyen flete (ver [`01-grano-kpis.md`](01-grano-kpis.md)).

## 2. `catalogo_productos.csv`

- **Grano:** una fila = un producto vendido. **Clave:** `product_id`.
- **Filas esperadas:** `COUNT(DISTINCT product_id)` de `order_items`.

| Columna | Tipo | ¿Nulo? | Descripción | Origen |
| :--- | :--- | :--- | :--- | :--- |
| `product_id` | `string` | No (clave) | Identificador del producto. | `order_items.product_id` |
| `categoria` | `string` | Sí | Categoría traducida al inglés; si no hay traducción, el nombre en portugués; nulo si el producto no tiene categoría. | `products.product_category_name` + `categoria_traduccion` |
| `unidades_vendidas` | `int64` | No (≥1) | Total de unidades vendidas (una fila de `order_items` = una unidad). | `COUNT(*)` de `order_items` |
| `ingresos` | `float64` | No (≥0) | Suma de `price` de los artículos (R$, **sin** flete). | `SUM(order_items.price)` |
| `precio_medio` | `float64` | No (≥0) | `ingresos / unidades_vendidas` (R$). | derivada |
| `pedidos` | `int64` | No (≥1) | Nº de pedidos distintos que incluyen el producto. | `COUNT(DISTINCT order_items.order_id)` |

## 3. `vendedores.csv`

- **Grano:** una fila = un vendedor con ventas. **Clave:** `seller_id`.
- **Filas esperadas:** `COUNT(DISTINCT seller_id)` de `order_items`.

| Columna | Tipo | ¿Nulo? | Descripción | Origen |
| :--- | :--- | :--- | :--- | :--- |
| `seller_id` | `string` | No (clave) | Identificador del vendedor. | `order_items.seller_id` |
| `estado` | `string` | Sí | Estado brasileño del vendedor. | `sellers.seller_state` |
| `ciudad` | `string` | Sí | Ciudad del vendedor. | `sellers.seller_city` |
| `ingresos` | `float64` | No (≥0) | Suma de `price` de los artículos (R$, **sin** flete). | `SUM(order_items.price)` |
| `pedidos` | `int64` | No (≥1) | Nº de pedidos distintos del vendedor. | `COUNT(DISTINCT order_items.order_id)` |
| `ticket_medio` | `float64` | No (≥0) | `ingresos / pedidos` (R$). | derivada |
| `productos` | `int64` | No (≥1) | Nº de productos distintos vendidos. | `COUNT(DISTINCT order_items.product_id)` |
| `valoracion_media` | `float64` | Sí | Media de la nota del pedido (1–5); nulo si no hay reseñas. | `AVG(order_reviews.review_score)` deduplicado por `(seller_id, order_id)` |

## 4. `entregas_retrasos.csv`

- **Grano:** una fila = un pedido. **Clave:** `order_id`.
- **Filas esperadas:** `COUNT(*)` de `orders` (99.441), incluidos cancelados y no entregados.

| Columna | Tipo | ¿Nulo? | Descripción | Origen |
| :--- | :--- | :--- | :--- | :--- |
| `order_id` | `string` | No (clave) | Identificador del pedido. | `orders.order_id` |
| `estado` | `string` | Sí | Estado brasileño del cliente (filtro de geografía). | `customers.customer_state` |
| `order_status` | `string` | No | Estado del pedido en `orders` (p. ej. `delivered`, `canceled`). | `orders.order_status` |
| `total_pagado` | `float64` | Sí | Suma de pagos del pedido, **con flete** (R$); nulo si el pedido no tiene pagos registrados. | `SUM(order_payments.payment_value)` |
| `fecha_compra` | `date` | No | Fecha de compra. | `orders.order_purchase_timestamp` |
| `fecha_entrega` | `date` | Sí | Fecha real de entrega; nulo si no se entregó. | `orders.order_delivered_customer_date` |
| `fecha_estimada` | `date` | Sí | Fecha estimada de entrega; nulo si no existe. | `orders.order_estimated_delivery_date` |
| `dias_entrega` | `Int64` | Sí | Días entre compra y entrega real; nulo si no aplica. | `DATEDIFF(entrega, compra)` |
| `dias_retraso` | `Int64` | Sí | Días de retraso (entrega − estimada); **puede ser negativo** si llegó antes; nulo si no aplica. | `DATEDIFF(entrega, estimada)` |
| `con_retraso` | `boolean` | Sí | `1` si `dias_retraso > 0`; `0` si `≤ 0`; nulo si no se entregó o faltan fechas. | derivada |

> `dias_entrega`, `dias_retraso` y `con_retraso` solo tienen valor cuando el pedido está
> `delivered` **y** tiene las dos fechas. `con_retraso = NULL` significa «no aplica» (no se cuenta
> ni como retraso ni como puntual), según [`01-grano-kpis.md`](01-grano-kpis.md).

## 5. `vendedores_dashboard.csv`

Agregado auxiliar del dashboard. Conserva el año de compra y el estado del **cliente** para que el
ranking de vendedores responda a los filtros globales; no reemplaza `vendedores.csv`, cuyo grano
sigue siendo una fila por vendedor.

- **Grano:** una fila = un vendedor, año y estado del cliente. **Clave compuesta:**
  `(seller_id, anio, estado)`.
- **Filas esperadas:** grupos distintos de `seller_id`, año de compra y `customer_state` en las
  líneas de `order_items`.

| Columna | Tipo | ¿Nulo? | Descripción | Origen |
| :--- | :--- | :--- | :--- | :--- |
| `seller_id` | `string` | No (clave) | Identificador del vendedor. | `order_items.seller_id` |
| `anio` | `int64` | No (clave) | Año de compra del pedido. | `YEAR(orders.order_purchase_timestamp)` |
| `estado` | `string` | No (clave) | Estado brasileño del cliente, igual al filtro global. | `customers.customer_state` |
| `ingresos` | `float64` | No (≥0) | Suma de `price` de los artículos (R$, sin flete). | `SUM(order_items.price)` |

## 6. `categorias_dashboard.csv`

Agregado auxiliar del dashboard. Conserva el año y el estado del cliente para que el ranking de
categorías responda a los filtros. Los productos sin categoría se etiquetan como `Sin categoría`.

- **Grano:** una fila = una categoría, año y estado del cliente. **Clave compuesta:**
  `(categoria, anio, estado)`.
- **Filas esperadas:** grupos distintos de categoría, año de compra y `customer_state` en las líneas
  de `order_items`.

| Columna | Tipo | ¿Nulo? | Descripción | Origen |
| :--- | :--- | :--- | :--- | :--- |
| `categoria` | `string` | No (clave) | Categoría traducida, nombre portugués o `Sin categoría`. | `products`, `categoria_traduccion` |
| `anio` | `int64` | No (clave) | Año de compra del pedido. | `YEAR(orders.order_purchase_timestamp)` |
| `estado` | `string` | No (clave) | Estado brasileño del cliente, igual al filtro global. | `customers.customer_state` |
| `ingresos` | `float64` | No (≥0) | Suma de `price` de los artículos (R$, sin flete). | `SUM(order_items.price)` |
| `unidades_vendidas` | `int64` | No (≥1) | Número de líneas de `order_items` en el grupo. | `COUNT(*)` |

## 7. Cómo consume el dashboard este contrato

- **Carga:** `pd.read_csv("output/<dataset>.csv")` dentro de `@st.cache_data`; parsear las
  columnas `date` con `pd.to_datetime(...)`. Si falta un CSV, mostrar el mensaje de
  [`03-dashboard.md`](03-dashboard.md).
- **Estados vacíos:** distinguir **dataset vacío** (0 filas en el CSV → «Sin datos» en todo) de
  **filtro sin resultados** (pedidos y facturación a `0`; ticket medio y % de retrasos «Sin datos»;
  gráficos «Sin datos»). Ver «Estados vacíos» arriba y [`01-grano-kpis.md`](01-grano-kpis.md).
- **KPIs de cabecera** (desde `entregas_retrasos.csv`, fórmulas en
  [`01-grano-kpis.md`](01-grano-kpis.md#cuatro-kpis-de-cabecera-del-dashboard)):

| KPI | Cálculo sobre el contrato |
| :--- | :--- |
| Pedidos realizados | `order_id` distintos (todas las filas). |
| Facturación total (R$) | `SUM(total_pagado)` donde `order_status == "delivered"`. |
| Ticket medio (R$) | facturación total / nº de pedidos entregados con `total_pagado` no nulo. |
| Entregas con retraso (%) | media de `con_retraso` sobre las filas con `con_retraso` no nulo, × 100. |

- **Filtros** (mínimo año y estado):
  - **Año** → `fecha_compra.dt.year` en pedidos/clientes; `anio` en los agregados de vendedores y categorías.
  - **Estado** → `estado` (estado del cliente) en todos los gráficos.
- **Gráficos por eje:** clientes (`clientes_actividad`), geografía (`entregas_retrasos.estado` o
  `vendedores.estado`), tiempo (`entregas_retrasos.fecha_compra` y `fecha_entrega`), vendedores y
  categorías (`vendedores_dashboard`, `categorias_dashboard`).

## 8. Decisiones a confirmar en la revisión

Estas son las decisiones que el contrato asume; conviene validarlas en la PR:

1. **Fecha de referencia de `recencia_dias`.** Acordada: la **fecha máxima de `ultima_compra`**
   del propio dataset (no «hoy»), para que el ETL sea idempotente y reproducible. Implementada en
   [`../queries/clientes_actividad.sql`](../queries/clientes_actividad.sql) (issue #15).
2. **Fechas a granularidad de día.** Los KPIs de entrega comparan por día de calendario, así que
   las fechas se exportan como `YYYY-MM-DD`. Si el dashboard necesitara la hora, habría que cambiar
   el tipo a `datetime`.
3. **Nulabilidad de geografía.** `estado`/`ciudad` pueden ser nulos si el origen no los trae; los
   filtros simplemente no los muestran.
4. **`valoracion_media` nula.** Un vendedor sin reseñas tiene `valoracion_media` nula (no `0`), para
   no falsear la media.
5. **`total_pagado` incluye flete** y `gasto_total` también; `ingresos` (producto y vendedor)
   **no**. No se comparan entre sí (ver [`01-grano-kpis.md`](01-grano-kpis.md)).

## 9. Criterios de aceptación (issue #8)

- [x] Columna y tipo por dataset documentados en `specs/`.
- [x] El contrato es suficiente para que el dashboard avance sin consultar MySQL.
- [ ] Validación del equipo (aprobación de la PR por otro miembro, ver [`../AGENTS.md`](../AGENTS.md) §9).
