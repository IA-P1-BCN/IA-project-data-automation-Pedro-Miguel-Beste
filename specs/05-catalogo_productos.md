# 05 · Dataset `catalogo_productos.csv`

Consulta: [`../queries/catalogo_productos.sql`](../queries/catalogo_productos.sql)

## Objetivo

Identificar los **productos y categorías clave** por volumen e ingresos, y analizar el catálogo.

## Grano

- **Una fila = un producto.**
- Clave del grano: `product_id`.
- Fuentes: `order_items`, `products`, `categoria_traduccion`.

## Columnas esperadas (propuesta)

| Columna | Descripción |
| :--- | :--- |
| `product_id` | Identificador del producto (clave). |
| `categoria` | Categoría traducida (inglés) si existe. |
| `unidades_vendidas` | Total de unidades vendidas. |
| `ingresos` | Suma de precio de los artículos vendidos. |
| `precio_medio` | Precio medio del producto. |
| `pedidos` | Nº de pedidos que incluyen el producto. |

## KPIs

Unidades vendidas, ingresos, precio medio, nº de pedidos.

## Validaciones de grano

- [ ] `product_id` sin nulos.
- [ ] `product_id` único (sin duplicados).
- [ ] `ingresos` coherente con la suma de `order_items` de esos productos.

## Notas

- Agregar `order_items` por `product_id` **antes** de unir con `products`/categorías.
- Unir la traducción de categoría por `product_category_name`; manejar categorías sin traducción.
