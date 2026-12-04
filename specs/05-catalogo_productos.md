# 05 · Dataset `catalogo_productos.csv`

Consulta: [`../queries/catalogo_productos.sql`](../queries/catalogo_productos.sql)

## Objetivo

Identificar los **productos y categorías clave** por volumen e ingresos, y analizar el catálogo.

## Grano

- **Una fila = un producto.**
- Clave del grano: `product_id`.
- Fuentes: `order_items`, `products`, `categoria_traduccion`.

## Columnas y tipos

Contrato completo (columna, tipo, nulabilidad y origen): [`08-contrato-csv.md`](08-contrato-csv.md#2-catalogo_productoscsv).

Clave del grano: `product_id`. Columnas: `product_id`, `categoria`, `unidades_vendidas`,
`ingresos`, `precio_medio`, `pedidos`.

## KPIs

Unidades vendidas, ingresos, precio medio, nº de pedidos.

## Validaciones de grano

- [ ] `product_id` sin nulos.
- [ ] `product_id` único (sin duplicados).
- [ ] `ingresos` coherente con la suma de `order_items` de esos productos.

## Notas

- Agregar `order_items` por `product_id` **antes** de unir con `products`/categorías.
- Unir la traducción de categoría por `product_category_name`; manejar categorías sin traducción.
- El join con `products` es `LEFT JOIN` para conservar el grano (`COUNT(DISTINCT product_id)`
  de `order_items`) aunque existan `product_id` huérfanos; en ese caso `categoria` queda nula
  (permitido por el contrato). El universo sigue siendo productos vendidos.
