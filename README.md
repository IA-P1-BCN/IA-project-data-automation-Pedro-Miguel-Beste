# IA Project · Data Automation — Olist

Automatización del análisis de datos de un marketplace brasileño (**Olist**) usando un
pipeline reproducible de extremo a extremo: **MySQL → ETL en Python → CSV → Dashboard en Streamlit**.

Un único comando extrae, valida y transforma los datos, genera varios CSV y un dashboard
interactivo los consume. No hay pasos manuales: si cambian los datos, se vuelve a ejecutar y
todo se actualiza.

```
MySQL (dataset Olist) ──► queries/*.sql ──► ETL Python (main.py) ──► output/*.csv ──► Dashboard Streamlit
```

---

## 📝 Descripción del proyecto

El dataset público de **Olist** contiene datos reales de un marketplace brasileño donde
vendedores pequeños publican productos y los clientes los compran: **99.441 pedidos entre
2016 y 2018**. A partir de esta base se construye un ETL que produce datasets analíticos ya
procesados (CSV) y un dashboard interactivo que permite explorarlos.

**Objetivos:**

- Automatizar la extracción de datos desde MySQL.
- Generar 3 o más datasets en formato CSV ya procesados.
- Construir un dashboard interactivo que lea esos CSV.
- Documentar y estructurar el proyecto para que cualquiera pueda ejecutarlo.

---

## 🗂️ Esquema de carpetas

```
IA-project-data-automation/
│
├── main.py                     ⭐ Punto de entrada: ejecuta el ETL (genera los CSV)
│
├── src/                        📦 Código fuente
│   ├── __init__.py             Marca el paquete `src`
│   ├── olist_ETL.py            Extracción, validación de grano, transformación y export
│   └── config.py               Configuración y lectura de variables desde .env
│
├── queries/                    📜 Consultas SQL (una por dataset, respetan el grano)
│   ├── clientes_actividad.sql
│   ├── catalogo_productos.sql
│   ├── vendedores.sql
│   └── entregas_retrasos.sql
│
├── kaggle/
│   ├── scripts/                Cargadores de las tablas Olist (versionados)
│   └── data/                   CSV descargados de Kaggle (locales, no se versionan)
│
├── output/                     📂 CSV generados por el ETL (no se versionan)
│   └── .gitkeep
│
├── dashboard/                  📊 Visualización
│   ├── app.py                  Dashboard Streamlit (lee output/*.csv)
│   └── README.md               Guía del dashboard
│
├── specs/                      📐 Especificaciones del proyecto
│   ├── README.md               Índice de specs
│   ├── 00-arquitectura.md      Flujo y contratos entre capas
│   ├── 01-grano-kpis.md        Grano y KPIs por dataset
│   ├── 02-etl.md               Especificación del pipeline ETL
│   ├── 03-dashboard.md         Especificación del dashboard
│   ├── 04-clientes_actividad.md
│   ├── 05-catalogo_productos.md
│   ├── 06-vendedores.md
│   ├── 07-entregas_retrasos.md
│   └── 08-contrato-csv.md      Contrato de columnas y tipos de los CSV
│
├── docs/                       📄 Documentación
│   ├── INSTRUCCIONES.md        Enunciado original del proyecto
│   └── ai-log.md               Seguimiento vivo de tareas y responsables
│
├── requirements.txt            Dependencias de Python (runtime)
├── requirements-dev.txt        Dependencias de desarrollo (pytest, ruff)
├── .python-version             Versión de Python del proyecto (3.12)
├── .env                        🔒 Credenciales (NO se sube a Git)
├── .env.example                Plantilla de variables de entorno
├── .gitignore
├── AGENTS.md                   Reglas y contexto para colaboradores y asistentes de IA
└── README.md                   Este documento
```

---

## 🧰 Tecnologías

- **Python 3.12** — lenguaje del ETL y del dashboard.
- **MySQL** — base de datos de origen (dataset Olist).
- **pandas** — manipulación y análisis de datos.
- **SQLAlchemy** + **mysql-connector-python** — conexión a MySQL.
- **python-dotenv** — variables de entorno.
- **Streamlit** — dashboard interactivo.
- **Plotly** — gráficos.
- **pytest** + **ruff** — pruebas y lint (solo desarrollo).
- **Git y GitHub** — control de versiones.

---

## 🚀 Instalación

### 1. Requisitos previos

- **Python 3.12** instalado (ver `.python-version`).
- MySQL instalado y en ejecución.
- Cuenta gratuita de [Kaggle](https://www.kaggle.com).

### 2. Descargar el dataset

Descarga el [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
y descomprime el `.zip` dentro de `kaggle/data/` (crea esa carpeta localmente si aún no existe).
Los CSV de origen no se suben a Git; los scripts de carga sí están versionados en `kaggle/scripts/`.
`docs/INSTRUCCIONES.md` conserva el enunciado original; para este repositorio, sigue las instrucciones
de este README y usa los scripts versionados.

### 3. Crear la base de datos y cargar las tablas

```sql
CREATE DATABASE olist CHARACTER SET utf8mb4;
```

Carga los CSV como tablas usando estos nombres para que todos trabajemos igual:

| Archivo CSV | Tabla en MySQL |
| :--- | :--- |
| `olist_customers_dataset.csv` | `customers` |
| `olist_orders_dataset.csv` | `orders` |
| `olist_order_items_dataset.csv` | `order_items` |
| `olist_order_payments_dataset.csv` | `order_payments` |
| `olist_order_reviews_dataset.csv` | `order_reviews` |
| `olist_products_dataset.csv` | `products` |
| `olist_sellers_dataset.csv` | `sellers` |
| `olist_geolocation_dataset.csv` | `geolocation` |
| `product_category_name_translation.csv` | `categoria_traduccion` |

Comprueba que se cargó todo: `SELECT COUNT(*) FROM orders;` debe devolver **99.441**.

Para cargar las tablas con los scripts del repositorio, desde la raíz y con `.env` configurado,
ejecuta cada comando una vez:

```bash
python -m kaggle.scripts.load_customers
python -m kaggle.scripts.load_orders
python -m kaggle.scripts.load_order_items
python -m kaggle.scripts.load_order_payments
python -m kaggle.scripts.load_order_reviews
python -m kaggle.scripts.load_products
python -m kaggle.scripts.load_sellers
python -m kaggle.scripts.load_geolocation
python -m kaggle.scripts.load_categoria_traduccion
```

Los cargadores usan las variables `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD` y `DB_NAME` de
`.env`, y se detienen si la tabla ya existe para no sobrescribir datos.

### 4. Entorno virtual y dependencias

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt

# Solo para desarrollo (tests y lint)
pip install -r requirements-dev.txt
```

### 5. Variables de entorno

Copia `.env.example` a `.env` y rellena tus credenciales:

```bash
cp .env.example .env
```

> 🔒 `.env` contiene credenciales y **no se sube a Git** (está en `.gitignore`).

Comprueba que la conexión funciona (debe imprimir «Conexión a MySQL correcta»):

```bash
python -m src.config
```

---

## ▶️ Uso

```bash
# 1) Genera los CSV en output/
python main.py

# 2) Abre el dashboard (lee output/*.csv)
streamlit run dashboard/app.py
```

---

## 📊 Grano y KPIs

> ⚠️ El **grano** es lo que representa exactamente una fila de cada dataset. Definirlo y
> respetarlo es el trabajo más importante del proyecto: si se mezclan granos con JOINs sin
> agregar antes, la facturación se infla (~26% en Olist). El ETL debe **validar el grano en
> cada ejecución**.

La cabecera del dashboard mostrará **facturación total** (importe pagado por pedidos entregados,
incluido el flete), **pedidos realizados**, **ticket medio**
y **porcentaje de entregas con retraso**. Las [fórmulas y fuentes](specs/01-grano-kpis.md#cuatro-kpis-de-cabecera-del-dashboard)
detallan qué pedidos entran en cada cálculo.

Las definiciones completas (reglas de validación y decisiones que protegen el grano) viven en
[`specs/01-grano-kpis.md`](specs/01-grano-kpis.md). Resumen:

| Dataset (`output/`) | Una fila = … | Clave del grano | KPIs principales |
| :--- | :--- | :--- | :--- |
| `clientes_actividad.csv` | Un cliente único | `customer_unique_id` | Nº de clientes, pedidos por cliente, ticket medio, gasto total, recencia |
| `catalogo_productos.csv` | Un producto vendido | `product_id` | Unidades vendidas, ingresos, precio medio, nº de pedidos |
| `vendedores.csv` | Un vendedor con ventas | `seller_id` | Ingresos, nº de pedidos, ticket medio, nº de productos, valoración media |
| `entregas_retrasos.csv` | Un pedido | `order_id` | Tiempo de entrega, días de retraso, % de entregas con retraso, % a tiempo |

El **contrato de columnas y tipos** de cada CSV está en [`specs/08-contrato-csv.md`](specs/08-contrato-csv.md).

---

## 📚 Documentación

- [`specs/`](specs/) — especificaciones técnicas (arquitectura, grano/KPIs, ETL, dashboard y datasets).
- [`docs/ai-log.md`](docs/ai-log.md) — seguimiento vivo de tareas completadas y **responsable** de cada una.
- [`dashboard/README.md`](dashboard/README.md) — guía del dashboard.

---

## 📦 Condiciones de entrega

- Repositorio en GitHub.
- Dashboard en Streamlit con **mínimo 4 KPIs**, **mínimo 4 gráficos** (clientes, geografía,
  tiempo, vendedores/categorías) y **mínimo 2 filtros** interactivos.
- Documentación completa: README con instalación/uso y explicación del proceso de automatización.

---

## 📄 Licencia y atribución

Dataset **Olist** — licencia **CC BY-NC-SA 4.0** (uso no comercial, con atribución a Olist).
