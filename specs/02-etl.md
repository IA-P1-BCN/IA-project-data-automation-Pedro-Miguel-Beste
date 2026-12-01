# 02 · Especificación del ETL

El ETL vive en `src/olist_ETL.py` y se orquesta desde `main.py`. Su trabajo: **extraer, validar,
transformar y exportar** los datasets definidos en `queries/`.

## 1. Configuración (`src/config.py`)

- Lee las variables de `.env` con `python-dotenv`.
- Expone los parámetros de conexión (host, puerto, usuario, contraseña, base `olist`).
- **Nunca** hardcodea credenciales. Si falta una variable, falla con un mensaje claro.

## 2. Conexión a la base de datos

- Motor SQLAlchemy: `mysql+mysqlconnector://<usuario>:<password>@<host>:<puerto>/<base>`.
- Driver: `mysql-connector-python`.
- Si la conexión falla, se informa y se detiene la ejecución.

## 3. Extracción

- Para cada dataset se ejecuta su archivo en `queries/` (`clientes_actividad.sql`,
  `catalogo_productos.sql`, `vendedores.sql`, `entregas_retrasos.sql`).
- El resultado se carga en un `DataFrame` de pandas.
- La lógica de agregación vive en el **SQL**; el ETL no "arregla" granos rotos en post-proceso.

## 4. Validación del grano (obligatoria en cada ejecución)

Por cada dataset se comprueba, según `01-grano-kpis.md`:

| Validación | Regla |
| :--- | :--- |
| Clave no nula | La clave del grano no puede tener valores nulos. |
| Clave única | Sin duplicados en la clave del grano. |
| Facturación coherente | Los ingresos cuadran con `order_payments` (dentro de tolerancia acordada). |
| Recuento razonable | Nº de filas coherente con las tablas origen. |

**Si cualquier validación falla, el ETL se detiene** con un mensaje que indique el dataset, la
validación rota y el detalle (p. ej. nº de duplicados).

## 5. Transformación

- Conversión de fechas a `datetime`.
- Tipos numéricos correctos (precios, cantidades, días).
- Nombres de columnas claros y en inglés/snake_case (respetando lo ya existente).
- Limpieza mínima justificada; el porqué complejo se documenta aquí.

## 6. Exportación

- Destino: `output/<nombre>.csv` (uno por dataset).
- Codificación **UTF-8**.
- Los CSV **no se versionan** (`.gitignore`).

## 7. Manejo de errores y mensajes

- Cada paso informa su progreso y su resultado (filas generadas).
- Errores de conexión, SQL o validación → mensaje legible y `exit code` distinto de 0.
- No se silencian excepciones.

## Criterios de aceptación

- [ ] `python main.py` genera los 4 CSV en `output/`.
- [ ] Las 4 validaciones de grano se ejecutan en cada corrida.
- [ ] Una validación forzada a fallar detiene el proceso con mensaje claro.
- [ ] Ejecutar dos veces produce los mismos resultados (idempotencia).
