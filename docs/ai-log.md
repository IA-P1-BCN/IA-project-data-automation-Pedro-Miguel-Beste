# 📓 ai-log · Seguimiento del proyecto

Documento **oficial y vivo** de seguimiento de tareas del proyecto. Debe reflejar siempre el
estado real: actualiza cada acción listada **en cuanto se complete**, aunque el bloque o issue padre
siga abierto.

**Última actualización:** 2026-12-07

## Convenciones de este documento

- Tarea pendiente: `- [ ] Descripción`.
- Tarea completada: `- [x] Descripción — _@miembro_` (nombre del miembro del equipo que la completó).
- Al completar una acción, marca inmediatamente su casilla y responsable; no esperes a cerrar el
  bloque ni todas sus subtareas. Actualiza también la fecha de "Última actualización" y, si el
  diseño cambió, el spec afectado en [`../specs/`](../specs/).
- Reglas completas en [`../AGENTS.md`](../AGENTS.md), sección 7.

## 👥 Equipo y responsables

| Miembro | Rol | GitHub |
| :--- | :--- | :--- |
| Miguel Matesanz | Data / ETL / Dashboard | `@mmatesanzg23` |
| Pedro | _(por definir)_ | `@PDguezPgr` |
| Beste Ozaydin | _(por definir)_ | `@BesteOzaydin` |

## 🗂️ Tablero de tareas (GitHub Projects)

Las tareas del proyecto se gestionan en el tablero
[**Olist Data Automation (Pedro y Miguel)**](https://github.com/orgs/IA-P1-BCN/projects/65),
enlazado a este repositorio. Está organizado en **bloques** (issue padre) con **subtareas**
(sub-issues):

| Bloque | Contenido |
| :--- | :--- |
| Base | MySQL/Olist, entorno virtual, `.env` |
| Contratos | Grano, KPIs y columnas CSV |
| Pipeline | `config.py`, `olist_ETL.py`, validaciones, `main.py` |
| SQL | Una consulta por dataset |
| Dashboard | Streamlit: carga, KPIs, 4 gráficos, filtros |
| Docs | README de entrega, `ai-log`, prueba end-to-end, PR final |
| Extras (P2) | Tabla descargable, mapa, botón re-ejecutar ETL |

**Vistas:** `Backlog` (tabla con `Labels`, `Bloque`, `Prioridad` y progreso de sub-issues),
`Kanban` (por Status) y `Se puede empezar` (solo tareas listas:
`status:"To do" -label:bloqueado`).

**Etiquetas de dependencia:** cada tarea bloqueada lleva `depende:#N` por cada subtarea que la
bloquea (p. ej. `depende:#11`); la etiqueta `bloqueado` marca que tiene dependencias pendientes y
se quita al cerrarlas.

**Prioridad de desarrollo:** `dev:1` = empezar ya (sin bloqueos), `dev:2` = tras cerrar nivel 1,
`dev:3` = depende de nivel 2, `dev:4` = nivel 4 o superior (al final). Se calcula por la cadena
de dependencias; permite ordenar el arranque dentro del `Backlog`.

**Dailies:** vista `Dailies` (board) con columnas `Nueva`, `En curso` y `Completadas`, agrupada
por el campo `Estado daily` y filtrada por la etiqueta `daily`. El workflow
[`.github/workflows/daily.yml`](../.github/workflows/daily.yml) crea una issue con la plantilla
de daily cada día laborable a las 9:00 (Europe/Madrid) y la añade a `Nueva`. Requiere el secret
`DAILY_TOKEN` (PAT con scopes `repo` y `project`). Las dailies se mueven manualmente a
`Completadas`, que hace de historial. Configuración y resolución de problemas:
[`daily.md`](daily.md).

> **Reparto pendiente:** las tareas están creadas sin asignar; se reparten entre Miguel y Pedro
> en el tablero.

---

## 🎯 Objetivos concretos

- [x] Automatizar la extracción de datos desde MySQL. — _@PDguezPgr_
- [x] Generar seis datasets CSV procesados (cuatro de negocio y dos agregados para el dashboard). — _@PDguezPgr, @mmatesanzg23_
- [x] Construir un dashboard interactivo que lea esos CSV. — _@BesteOzaydin, @mmatesanzg23_
- [x] Documentar y estructurar el proyecto para que cualquiera pueda ejecutarlo. — _@mmatesanzg23_

## 🔎 Análisis objetivo

- [x] Comportamiento de clientes y patrones de compra. — _@BesteOzaydin_
- [ ] Distribución geográfica de ingresos (estados y ciudades de Brasil). El dashboard cubre estados; falta la vista por ciudad.
- [ ] Tendencias temporales de pedidos, pagos y tiempos de entrega. El gráfico cubre pedidos y entregas mensuales; faltan pagos y duración de entrega.
- [x] Identificación de vendedores y categorías clave mediante rankings por ingresos. — _@mmatesanzg23_

## 🧭 Lo que tienen que decidir

- [x] Definir el **grano** de cada dataset (ver [`specs/01-grano-kpis.md`](../specs/01-grano-kpis.md)). — _@PDguezPgr_
- [x] Definir los **KPIs** a mostrar. — _@BesteOzaydin_
- [x] Definir las **columnas y tipos** de cada CSV (contrato ETL → dashboard, ver [`specs/08-contrato-csv.md`](../specs/08-contrato-csv.md)). — _@PDguezPgr_
- [x] Escribir las **seis consultas SQL** para los cuatro datasets de negocio y los dos agregados auxiliares, respetando su grano (`queries/*.sql`). — _@mmatesanzg23, @PDguezPgr_
- [x] Documentar el grano y los KPIs en el [`README.md`](../README.md). — _@PDguezPgr, @BesteOzaydin_

## 📦 Condiciones de entrega

- [x] Repositorio en GitHub. — _@mmatesanzg23_
- [x] Dashboard en Streamlit con **mínimo 4 KPIs** arriba (`st.metric`). — _@BesteOzaydin_
- [x] **Mínimo 4 gráficos** que cubren los 4 ejes: clientes, geografía, tiempo, vendedores/categorías. — _@BesteOzaydin, @mmatesanzg23_
- [x] **Mínimo 2 filtros** interactivos (año y estado del cliente) aplicados a KPIs y gráficos. — _@BesteOzaydin, @mmatesanzg23_
- [x] Documentación completa: README con instrucciones de instalación y uso. — _@mmatesanzg23_
- [x] Explicación del proceso de automatización (MySQL → ETL → CSV → dashboard). — _@mmatesanzg23_

## 🧰 Tecnologías instaladas

- [x] Python 3.12 instalado (ver `.python-version`).
- [x] MySQL instalado y en ejecución.
- [x] Base de datos `olist` creada (`SELECT COUNT(*) FROM orders;` = 99.441).
- [x] Dataset Olist descargado de Kaggle y tablas cargadas.
- [x] pandas.
- [x] SQLAlchemy.
- [x] mysql-connector-python.
- [x] python-dotenv.
- [x] Streamlit.
- [x] Plotly.
- [x] Git y cuenta de GitHub.
- [x] Entorno virtual (`.venv`) creado e instalado (`pip install -r requirements.txt`). — _@BesteOzaydin_
- [x] Herramientas de desarrollo instaladas (`pip install -r requirements-dev.txt`). — _@mmatesanzg23_
- [x] Variables de conexión configuradas en `.env` y documentadas en `.env.example`; `src/config.py` las carga y valida (issue #4). — _@mmatesanzg23_

---

## 🛠️ Tareas de implementación

> Para repartir con el compañero/a. Anota el responsable al completar.

### Pipeline de datos

- [x] Implementar la conexión a la base de datos (`src/config.py` + `src/olist_ETL.py`). — _@PDguezPgr_
- [x] Escribir las seis consultas SQL de datasets de negocio y agregados de dashboard respetando el grano. — _@mmatesanzg23, @PDguezPgr_
- [x] Implementar las **validaciones de grano** en cada ejecución. — _@PDguezPgr_
- [x] Exportar los seis CSV a `output/`. — _@PDguezPgr_
- [x] `main.py` con manejo de errores y mensajes claros. — _@PDguezPgr_

### Dashboard

- [x] Cargar los CSV con pandas (`@st.cache_data`). — _@BesteOzaydin_
- [x] KPIs principales con `st.metric`. — _@BesteOzaydin_
- [x] Los 4 gráficos con Plotly. — _@mmatesanzg23_
  - [x] Distribución de pedidos por cliente con filtros de año y estado. — _@BesteOzaydin_
  - [x] Facturación por estado del cliente con filtros de año y estado. — _@BesteOzaydin_
  - [x] Evolución mensual de pedidos y entregas con filtros de año y estado (issue #24). — _@mmatesanzg23_
  - [x] Rankings de vendedores y categorías por ingresos, filtrados por año y estado del cliente (issue #25). — _@mmatesanzg23_
- [x] Filtros interactivos en la barra lateral (#26): afectan a KPIs y gráficos. — _@mmatesanzg23_
- [x] Documentar cómo ejecutarlo (`dashboard/README.md`). — _@mmatesanzg23_

### 🌟 Extras (opcionales)

- [x] Tabla de datos ordenable y descargable con selector de los seis CSV. — _@mmatesanzg23_
- [x] Mapa de Brasil con la facturación por estado (issue #35). — _@BesteOzaydin_
  - [x] Añadir el contorno nacional del IBGE al mapa de facturación. — _@BesteOzaydin_
- [x] Botón para re-ejecutar el ETL desde el dashboard. — _@PDguezPgr_

---

## 🗒️ Bitácora de progreso

Registra aquí cada tarea completada, con fecha y miembro (además de marcarla arriba).

| Fecha | Tarea completada | Miembro |
| :--- | :--- | :--- |
| 2026-12-01 | Creación de documentación base (`README.md`, `AGENTS.md`, `specs/`, `ai-log`) | _@mmatesanzg23_ |
| 2026-12-01 | Vinculación del repositorio y definición del flujo de ramas/PRs | _@mmatesanzg23_ |
| 2026-12-01 | Creación del tablero GitHub Projects (#65) con bloques, sub-issues y vistas | _@mmatesanzg23_ |
| 2026-12-01 | Etiquetas de bloqueo (`depende:#N`) y prioridad de desarrollo (`dev:1`–`dev:4`) visibles en la vista Backlog | _@mmatesanzg23_ |
| 2026-12-01 | Plantilla de Pull Request en `.github/pull_request_template.md` | _@mmatesanzg23_ |
| 2026-12-01 | Vista `Dailies` (Nueva / En curso / Completadas) y workflow diario a las 9:00 Europe/Madrid | _@mmatesanzg23_ |
| 2026-12-01 | Norma obligatoria: solo el compañero que no abrió la PR puede aprobarla y mergearla | _@mmatesanzg23_ |
| 2026-12-01 | Dependencias runtime/dev y estandarización del proyecto en Python 3.12 | _@mmatesanzg23_ |
| 2026-12-01 | CI en PRs: Ruff, compilación Python y marcado automático de las casillas aplicables | _@mmatesanzg23_ |
| 2026-12-01 | Carga de Olist en MySQL: 9 tablas verificadas e `orders` con 99.441 pedidos (issue #2) | _@mmatesanzg23_ |
| 2026-12-01 | Montaje inicial del proyecto junto a @mmatesanzg23: documentación base, specs, tablero y flujo de PRs | _@PDguezPgr_ |
| 2026-12-02 | Grano y clave de los 4 datasets en `specs/01-grano-kpis.md` y `README.md` (issue #6, PR #46) | _@PDguezPgr_ |
| 2026-12-02 | Configuración de `.env` y `.env.example`, con carga y validación en `src/config.py` (issue #4) | _@mmatesanzg23_ |
| 2026-12-02 | Contrato de columnas y tipos de los 4 CSV en `specs/08-contrato-csv.md` (issue #8) | _@PDguezPgr_ |
| 2026-12-02 | Scripts de carga Olist versionados en `kaggle/scripts/`; CSV de origen locales en `kaggle/data/` y excluidos de Git | _@mmatesanzg23_ |
| 2026-12-02 | Conexión a MySQL en `src/config.py`: URL de SQLAlchemy, motor y prueba `SELECT 1` (issue #10) | _@PDguezPgr_ |
| 2026-12-02 | Consulta `queries/clientes_actividad.sql` a grano `customer_unique_id`, con validación de grano y recencia sobre la fecha máxima de compra (issue #15) | _@mmatesanzg23_ |
| 2026-12-02 | Implementación del ETL (`src/olist_ETL.py`) y `main.py`: extrae, valida y exporta los datasets a `output/` según el contrato (issue #11) | _@PDguezPgr_ |
| 2026-12-03 | Cuatro KPIs de Streamlit con filtros de año y estado (issue #21, PR #58) | _@BesteOzaydin_ |
| 2026-12-03 | Consulta `queries/catalogo_productos.sql` a grano `product_id`, con ingresos sin flete y categoría traducida (issue #16) | _@mmatesanzg23_ |
| 2026-12-03 | Consulta `queries/vendedores.sql` a grano `seller_id`, con reseñas agregadas por pedido antes de promediar (issue #17) | _@mmatesanzg23_ |
| 2026-12-03 | Consulta `queries/entregas_retrasos.sql` a grano `order_id`, con pagos agregados y retraso en días naturales (issue #18) | _@mmatesanzg23_ |
| 2026-12-04 | Validaciones reutilizables de grano en el ETL: clave no nula/única, recuento esperado y facturación coherente con tolerancia 0,01 BRL (issue #12) | _@PDguezPgr_ |
| 2026-12-04 | `main.py`: orquestación con mensajes de progreso por dataset, resumen final y errores en `stderr` con exit code 1 (issue #13) | _@PDguezPgr_ |
| 2026-12-04 | Gráfico temporal mensual de pedidos por fecha de compra y entregas por fecha efectiva, con filtros de año y estado (issue #24) | _@mmatesanzg23_ |
| 2026-12-04 | Rankings filtrables de vendedores y categorías por ingresos, con agregados auxiliares del dashboard (issue #25) | _@mmatesanzg23_ |
| 2026-12-04 | Filtros de año y estado aplicados a todos los gráficos del dashboard (issue #26) | _@mmatesanzg23_ |
| 2026-12-04 | README de entrega actualizado con instalación, uso, automatización, seis CSV y enlaces a specs/ai-log (issue #29) | _@mmatesanzg23_ |
| 2026-12-04 | Revisión de objetivos y criterios de entrega en `ai-log.md`; quedan pendientes los análisis completos por ciudad y las tendencias de pagos/tiempos de entrega | _@mmatesanzg23_ |
| 2026-12-04 | Tabla seleccionable, ordenable y descargable para los seis CSV con filtros aplicables (issue #34) | _@mmatesanzg23_ |
| 2026-12-05 | Botón **Re-ejecutar ETL** en la barra lateral del dashboard: lanza `main.py` en un subproceso, limpia la caché y recarga los CSV (issue #36) | _@PDguezPgr_ |
