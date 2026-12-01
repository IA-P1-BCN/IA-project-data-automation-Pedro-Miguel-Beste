# Especificaciones del proyecto

Esta carpeta contiene el **"qué"** de cada pieza del proyecto: arquitectura, grano y KPIs, ETL,
dashboard y un spec por cada dataset generado. El **"cómo"** vive en el código; aquí se documenta
la intención, los contratos y las validaciones.

> Mantén los specs actualizados: si el diseño cambia, actualiza el archivo afectado
> (ver [`../AGENTS.md`](../AGENTS.md), sección 7).

## Índice

| Spec | Contenido |
| :--- | :--- |
| [`00-arquitectura.md`](00-arquitectura.md) | Flujo del pipeline, capas y contratos entre ellas. |
| [`01-grano-kpis.md`](01-grano-kpis.md) | Grano y KPIs de cada dataset (propuesta a validar). |
| [`02-etl.md`](02-etl.md) | Conexión, extracción, validación de grano, transformación y export. |
| [`03-dashboard.md`](03-dashboard.md) | KPIs, gráficos, filtros y caché del dashboard. |
| [`04-clientes_actividad.md`](04-clientes_actividad.md) | Dataset `clientes_actividad.csv`. |
| [`05-catalogo_productos.md`](05-catalogo_productos.md) | Dataset `catalogo_productos.csv`. |
| [`06-vendedores.md`](06-vendedores.md) | Dataset `vendedores.csv`. |
| [`07-entregas_retrasos.md`](07-entregas_retrasos.md) | Dataset `entregas_retrasos.csv`. |

## Cómo usar estos specs

1. Antes de escribir una consulta, lee `01-grano-kpis.md` y el spec del dataset.
2. Antes de tocar el ETL, lee `02-etl.md` (sobre todo las validaciones obligatorias).
3. Antes de tocar el dashboard, lee `03-dashboard.md` (mínimos de entrega).
4. Si tomas una decisión que cambia el diseño, actualiza el spec correspondiente.
