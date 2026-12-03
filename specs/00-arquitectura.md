# 00 · Arquitectura del pipeline

## Flujo de extremo a extremo

```
┌─────────────┐   queries/*.sql   ┌───────────────────────┐   output/*.csv   ┌──────────────────────┐
│  MySQL      │ ────────────────► │  ETL Python           │ ───────────────► │  Dashboard Streamlit │
│  (Olist)    │                   │  main.py + src/        │                  │  dashboard/app.py    │
└─────────────┘                   └───────────────────────┘                  └──────────────────────┘
      ▲                                     │                                          │
      └──── credenciales .env ◄─────────────┘                                          │
                                                                                       ▼
                                                                              lee output/*.csv
```

El dashboard **nunca** consulta MySQL directamente: solo lee los CSV producidos por el ETL.
Esto separa responsabilidades y permite (re)generar los datos sin tocar el dashboard.

## Capas y contratos

| Capa | Archivo(s) | Entrada | Salida | Contrato |
| :--- | :--- | :--- | :--- | :--- |
| Configuración | `src/config.py` | `.env` | Configuración, URL y motor SQLAlchemy | Credenciales nunca hardcodeadas; `.env` no se versiona. |
| Consultas | `queries/*.sql` | — | SQL que respeta el grano | Una fila = la unidad declarada en `01-grano-kpis.md`. |
| Extracción/Transformación | `src/olist_ETL.py` | SQL + conexión | `DataFrame` validado | Ejecuta SQL, valida grano, transforma, exporta. |
| Orquestación | `main.py` | — | `output/*.csv` | Un comando (`python main.py`) genera todos los CSV; aborta con mensaje claro si falla una validación. |
| Consumo | `dashboard/app.py` | `output/*.csv` | UI Streamlit | Lee CSV con `@st.cache_data`; nunca escribe datos. |

> El **contrato de columnas y tipos** de los `output/*.csv` que el ETL entrega al dashboard está en
> [`08-contrato-csv.md`](08-contrato-csv.md).

## Flujo de ejecución

1. `main.py` carga la configuración desde `.env`.
2. Crea la conexión (SQLAlchemy + mysql-connector-python).
3. Para cada dataset: ejecuta su `.sql` de `queries/`, carga el resultado en un `DataFrame`.
4. **Valida el grano** (ver `02-etl.md`). Si falla, detiene la ejecución.
5. Transforma (tipos, fechas, limpieza) y exporta `output/<dataset>.csv` (UTF-8).
6. Informa por consola qué se generó y con cuántas filas.

## Principios de diseño

- **Idempotente:** ejecutar el ETL varias veces produce los mismos CSV.
- **Fallar rápido y claro:** una validación rota detiene el proceso con un mensaje legible.
- **Una responsabilidad por archivo:** config, extracción/transformación y orquestación separados.
- **Sin secretos en el código:** todo lo sensible va a `.env`.

## Estructura (resumen)

Ver el esquema completo en el [`README.md`](../README.md) raíz. Las carpetas relevantes para esta
arquitectura son `queries/`, `src/`, `output/` y `dashboard/`.
