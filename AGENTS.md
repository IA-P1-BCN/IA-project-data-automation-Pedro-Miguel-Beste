# AGENTS.md

Guía de contexto y reglas para **colaboradores y asistentes de IA** que trabajen en este
repositorio. Léela antes de tocar código o documentación.

---

## 1. Qué es este proyecto

Pipeline de automatización de datos construido sobre el dataset público **Olist** (marketplace
brasileño, 99.441 pedidos entre 2016 y 2018).

**Flujo de extremo a extremo:**

```
MySQL (tablas Olist) ──► queries/*.sql ──► ETL Python (main.py, src/) ──► output/*.csv ──► Dashboard Streamlit (dashboard/app.py)
```

**Objetivos:** automatizar la extracción desde MySQL, generar ≥3 datasets CSV ya procesados,
construir un dashboard interactivo que los lea y documentar todo para que cualquiera lo ejecute.

Enunciado original: [`docs/INSTRUCCIONES.md`](docs/INSTRUCCIONES.md).

---

## 2. Stack

- Python 3.12 (ver `.python-version`)
- MySQL (base `olist`)
- pandas, SQLAlchemy + mysql-connector-python, python-dotenv
- Streamlit + Plotly
- Git / GitHub

Dependencias runtime en [`requirements.txt`](requirements.txt) y de desarrollo en
[`requirements-dev.txt`](requirements-dev.txt) (`pytest`, `ruff`).

---

## 3. Estructura y responsabilidades de cada capa

| Ruta | Responsabilidad |
| :--- | :--- |
| `queries/*.sql` | Una consulta por dataset. Cada una **respeta el grano** declarado en `specs/01-grano-kpis.md`. |
| `src/config.py` | Carga la configuración y credenciales desde `.env` (nunca hardcodear). |
| `src/olist_ETL.py` | Extrae (ejecuta los `.sql`), **valida el grano**, transforma y exporta CSV. |
| `main.py` | Punto de entrada: orquesta el ETL, manejo de errores y mensajes claros. |
| `output/*.csv` | Salida del ETL. **No se versionan** (en `.gitignore`). |
| `dashboard/app.py` | Lee `output/*.csv` (con `@st.cache_data`) y renderiza KPIs, gráficos y filtros. |
| `specs/` | Especificaciones que describen el "qué" de cada pieza. |
| `docs/ai-log.md` | Seguimiento vivo de tareas y responsables. |
| `.github/workflows/ci.yml` | En cada PR a `dev` o `main`, ejecuta Ruff y comprueba la sintaxis Python; actualiza las casillas automatizables de la plantilla. |

---

## 4. Comandos

```bash
# Activar entorno virtual (Windows)
.venv\Scripts\activate

# Generar los CSV
python main.py

# Abrir el dashboard
streamlit run dashboard/app.py

# Comprobaciones de calidad (también ejecutadas en CI)
ruff check .
python -m compileall -q main.py src dashboard
```

> `pytest` está disponible en `requirements-dev.txt`; se incorporará al CI cuando haya pruebas
> automatizadas en el repositorio.

---

## 5. Regla crítica: el grano

Una fila de cada dataset representa **una unidad concreta** (un pedido, un cliente, un vendedor…).
Un pedido puede tener varios artículos, pagos y reseñas. **Si se hace JOIN de `orders` con
`order_items`, `order_payments` y `order_reviews` sin agregar antes, la facturación se infla
(~26% en Olist).**

Reglas obligatorias:

1. Antes de escribir una consulta, completa la frase: *"cada fila de mi resultado es un/una ______"*.
2. **El ETL debe validar el grano en cada ejecución** (sin duplicados en la clave del grano,
   facturación total coherente con pagos, sin claves nulas). Si la validación falla, el ETL debe
   detenerse con un mensaje claro.
3. No mezclar granos en un mismo dataset sin agregar previamente.

Definiciones en [`specs/01-grano-kpis.md`](specs/01-grano-kpis.md).

---

## 6. Convenciones

- **Idioma:** documentación y mensajes en **español**; nombres de código en inglés salvo los ya existentes.
- **Configuración:** toda credencial/parámetro de conexión va en `.env` y se lee vía `src/config.py`.
  Nunca commitear `.env` ni secretos.
- **Datos generados:** los CSV viven en `output/` y **no** se versionan.
- **Estilo:** seguir el estilo y las librerías ya presentes; no añadir librerías sin acordarlo.
- **Sin comentarios obvios** en el código; el "por qué" complejo va en `specs/`.

---

## 7. Mantenimiento obligatorio de la documentación

Después de **completar una tarea con éxito**:

1. Actualiza [`docs/ai-log.md`](docs/ai-log.md):
   - Marca el ítem como hecho (`- [ ]` → `- [x]`).
   - **Anota el nombre del miembro del equipo que la completó** (formato `— _@miembro_`).
   - Actualiza la fecha de "Última actualización".
2. Actualiza el spec afectado en `specs/` si el diseño cambió.
3. Mantén este `AGENTS.md` al día si cambian comandos, estructura o reglas.

La documentación siempre debe reflejar el estado real del proyecto.

---

## 8. Estado actual

Scaffold creado (`main.py`, `src/*.py`, `dashboard/app.py`, `queries/*.sql` están **vacíos**).
Documentación base lista: `README.md`, `AGENTS.md`, `specs/` y `docs/ai-log.md`.
El grano y los KPIs son una **propuesta pendiente de validar** por el equipo.

---

## 9. Flujo de ramas y PRs (Git)

Repositorio: `IA-P1-BCN/IA-project-data-automation-Pedro-Miguel`.
Equipo: **Miguel** (`@mmatesanzg23`) y **Pedro** (`@PDguezPgr`).

Tablero de tareas: [Olist Data Automation (Pedro y Miguel)](https://github.com/orgs/IA-P1-BCN/projects/65).
Cada tarea se trabaja desde su issue (bloques = issues padre, subtareas = sub-issues).

```
main   ← solo merges desde dev (releases / hitos)
  └─ dev   ← integración; recibe las PRs aprobadas
       └─ feat/<tarea>   ← una por tarea completada; PR → dev
```

Reglas:

1. **`main`** es la rama estable: **nunca** recibe commits directos. Solo se actualiza con merges
   desde `dev` en hitos o al cierre de la semana de entrega.
2. **`dev`** es la rama de integración: recibe todas las PRs aprobadas.
3. Cada tarea completada se sube en una **rama provisional** creada **desde `dev`**:
   `feat/<nombre-en-kebab-case>` (sin espacios ni acentos), p. ej. `feat/etl-validacion-grano`.
   - Antes de crearla: `git switch dev` y `git pull origin dev`.
   - Nombre alineado con la tarea de [`docs/ai-log.md`](docs/ai-log.md).
4. Se abre una **PR siempre hacia `dev`**. **La aprobación y el merge son obligatorios por parte
   del otro miembro**: solo quien **no** abrió la PR puede aprobarla y mergearla. El autor nunca
   aprueba ni mergea su propia PR, aunque tenga permisos de administrador.
5. Tras la aprobación **del compañero**: el compañero hace el merge a `dev` y se **borra la rama**
   `feat/<tarea>`. Sin esa aprobación, la PR no se mergea.
6. Después del merge, actualizar [`docs/ai-log.md`](docs/ai-log.md) (ítem hecho + `— _@miembro_`).
7. `dev` → `main` solo mediante PR en hitos; no hacer pushes directos a `main`.

**Excepción de arranque (bootstrap):** la documentación base inicial se subió una única vez
directo a `main` para crear el historial del repositorio. A partir de ahí se aplica el flujo anterior.

Comandos de referencia:

```bash
git switch dev
git pull origin dev
git switch -c feat/<tarea>
# ...trabajo y commits...
git push -u origin feat/<tarea>
# Abrir PR → dev en GitHub y pedir revisión al compañero
```
