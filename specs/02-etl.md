# 02 · Especificación del ETL

El ETL vive en `src/olist_ETL.py` y se orquesta desde `main.py`. Su trabajo: **extraer, validar,
transformar y exportar** los datasets definidos en `queries/`.

## 1. Configuración (`src/config.py`)

- Lee el `.env` de la raíz del proyecto con `python-dotenv`, independientemente del directorio
  desde el que se ejecute Python.
- Usa `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD` y `DB_NAME`.
- Expone los parámetros mediante `get_database_config()`, que devuelve un `DatabaseConfig` con
  puerto entero.
- Expone `get_database_url()`, que construye la URL de SQLAlchemy con `URL.create` (sin concatenar
  cadenas, para que una contraseña con caracteres especiales no rompa la conexión).
- Expone `get_engine()`, que crea el motor de SQLAlchemy (`mysql+mysqlconnector`, `pool_pre_ping`).
- Expone `test_connection()`, que ejecuta `SELECT 1` y lanza `ConnectionError` con un mensaje claro
  (host, puerto y base; nunca la contraseña). `python -m src.config` prueba la conexión.
- La configuración falla con `ValueError` si falta o está vacía una variable, si el puerto no es
  entero o si no está entre 1 y 65535. El mensaje identifica las variables o el problema sin
  mostrar sus valores.
- **Nunca** hardcodea ni registra credenciales. `.env` está excluido de Git; `.env.example` contiene
  únicamente valores de ejemplo.

## 2. Conexión a la base de datos

- Motor SQLAlchemy: `mysql+mysqlconnector`, construido con `URL.create` a partir de
  `get_database_config()` (no se concatena la cadena de conexión).
- Driver: `mysql-connector-python`.
- Si la conexión falla, se informa y se detiene la ejecución; `test_connection()` lanza un
  `ConnectionError` claro sin exponer la contraseña.

## 3. Extracción

- Para cada dataset se ejecuta su archivo en `queries/` (`clientes_actividad.sql`,
  `catalogo_productos.sql`, `vendedores.sql`, `entregas_retrasos.sql`,
  `vendedores_dashboard.sql`, `categorias_dashboard.sql`).
- Las consultas **no fijan el esquema**: usan la base de la conexión (`DB_NAME`), para que el
  proyecto funcione aunque la base no se llame `olist`.
- El resultado se carga en un `DataFrame` de pandas.
- La lógica de agregación vive en el **SQL**; el ETL no "arregla" granos rotos en post-proceso.

## 4. Validación del grano (obligatoria en cada ejecución)

Por cada dataset se comprueba, según `01-grano-kpis.md`:

| Validación | Regla |
| :--- | :--- |
| Clave no nula | Todas las columnas de la clave del grano no pueden tener valores nulos. |
| Clave única | Sin duplicados en la clave simple o compuesta del grano. |
| Facturación coherente | Los ingresos cuadran con `order_payments` (dentro de tolerancia acordada). |
| Recuento razonable | Nº de filas coherente con las tablas origen. |

**Si cualquier validación falla, el ETL se detiene** con un mensaje que indique el dataset, la
validación rota y el detalle (p. ej. nº de duplicados).

Las validaciones reutilizables viven en [`../src/validaciones.py`](../src/validaciones.py)
(`validar_clave`, `validar_recuento`, `validar_facturacion`) y `run_etl()` las ejecuta en cada
corrida, antes de transformar y exportar. Las consultas de referencia son:

| Dataset | Recuento esperado | Facturación a reconciliar |
| :--- | :--- | :--- |
| `clientes_actividad` | `COUNT(DISTINCT customer_unique_id)` de `customers` | `SUM(order_payments.payment_value)` |
| `catalogo_productos` | `COUNT(DISTINCT product_id)` de `order_items` | `SUM(order_items.price)` |
| `vendedores` | `COUNT(DISTINCT seller_id)` de `order_items` | `SUM(order_items.price)` |
| `entregas_retrasos` | `COUNT(*)` de `orders` | `SUM(order_payments.payment_value)` de los pedidos de `orders` |
| `vendedores_dashboard` | Grupos distintos de vendedor, año y estado del cliente | `SUM(order_items.price)` |
| `categorias_dashboard` | Grupos distintos de categoría, año y estado del cliente | `SUM(order_items.price)` |

La reconciliación de importes admite una tolerancia de **0,01 BRL**.

## 5. Transformación

- Conversión de fechas a `datetime`.
- Tipos numéricos correctos (precios, cantidades, días).
- Nombres de columnas claros y en inglés/snake_case (respetando lo ya existente).
- Limpieza mínima justificada; el porqué complejo se documenta aquí.

## 6. Exportación

- Destino: `output/<nombre>.csv` (uno por dataset).
- Codificación **UTF-8 sin BOM**.
- Columnas y tipos según el contrato [`08-contrato-csv.md`](08-contrato-csv.md): coma como
  separador, punto decimal, fechas `YYYY-MM-DD` y nulos como campo vacío.
- Orden **determinista por la clave del grano**, para que la salida sea idempotente.
- Los CSV **no se versionan** (`.gitignore`).

## 7. Manejo de errores y mensajes

- Cada paso informa su progreso y su resultado (filas generadas).
- `run_etl()` acepta un callback `on_progress`; `main.py` lo conecta a la salida estándar e
  informa del dataset, las filas y el fichero generado.
- Errores de conexión, SQL o validación → mensaje legible y `exit code` distinto de 0.
- Los errores se escriben en `stderr` con el prefijo `Error en el ETL:`.
- No se silencian excepciones.

## Criterios de aceptación

- [ ] `python main.py` genera los 6 CSV en `output/`.
- [x] Las validaciones de grano se ejecutan en cada corrida.
- [x] Una validación forzada a fallar detiene el proceso con mensaje claro.
- [ ] Ejecutar dos veces produce los mismos resultados (idempotencia).
