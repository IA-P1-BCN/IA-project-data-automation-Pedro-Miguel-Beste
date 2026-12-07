# 03 · Especificación del dashboard

El dashboard vive en `dashboard/app.py` (Streamlit + Plotly) y **solo lee** los CSV de `output/`
generados por el ETL. No consulta MySQL ni escribe datos. Como extra opcional, un botón de la
barra lateral puede lanzar `main.py` en un subproceso para regenerar esos CSV.

## Carga de datos

- Leer `output/*.csv` con `pandas`.
- Envolver la carga en `@st.cache_data` para no re-leer en cada interacción.
- Las columnas y tipos esperados de cada CSV están en el contrato
  [`08-contrato-csv.md`](08-contrato-csv.md); parsear las columnas de fecha con `pd.to_datetime`.
- Si falta un CSV, mostrar un mensaje claro indicando ejecutar `python main.py`.

## KPIs (mínimo 4)

Mostrar arriba con `st.metric`, según las [fórmulas y fuentes acordadas](01-grano-kpis.md#cuatro-kpis-de-cabecera-del-dashboard):

1. Facturación total.
2. Pedidos realizados.
3. Ticket medio.
4. % de entregas con retraso.

## Gráficos (mínimo 4, uno por eje del análisis)

Usar **Plotly**. Cubrir los 4 ejes:

| Eje | Gráfico propuesto |
| :--- | :--- |
| Clientes | Distribución del total histórico de pedidos por cliente. El año y el estado seleccionan clientes por su pedido más reciente. |
| Geografía | Facturación por estado del cliente en Brasil (barras). Suma de pagos de pedidos entregados, con flete. Los pedidos sin estado quedan fuera del gráfico. |
| Tiempo | Serie mensual de pedidos por `fecha_compra` y entregas realizadas por `fecha_entrega`. El año filtra por fecha de compra y el estado por estado del cliente. |
| Vendedores/categorías | Top 10 vendedores y top 10 categorías por ingresos, filtrados por año y estado del cliente desde sus agregados de dashboard. |

## Filtros interactivos (mínimo 2)

En la barra lateral (`st.sidebar`). Propuesta: **año** y **estado**. Los filtros deben afectar a
KPIs y gráficos de forma coherente.

## Extras (opcionales)

- [x] Tabla de datos ordenable y descargable para los seis CSV.
- [x] Mapa de Brasil con facturación por estado.
- [x] Botón para re-ejecutar el ETL desde el dashboard.

El botón **Re-ejecutar ETL** de la barra lateral lanza `main.py` en un subproceso con el mismo
intérprete y desde la raíz del repositorio. Si termina con código 0, limpia la caché de
Streamlit y recarga los CSV; si falla, muestra el código de salida y la salida del proceso.
El dashboard sigue sin conectarse a MySQL directamente.

El mapa usa la misma facturación y los mismos filtros que el gráfico de barras por estado.
Las unidades federativas sin datos para la selección aparecen en gris.

La tabla permite seleccionar un CSV, ordenar sus filas desde las cabeceras y descargar en CSV las
filas mostradas. Aplica los filtros globales cuando el dataset tiene esas dimensiones: año de compra
y estado del cliente en pedidos y agregados auxiliares; última compra y estado en clientes. Los
datasets históricos de productos y vendedores se muestran completos con un aviso.

## Documentación

- `dashboard/README.md` explica cómo abrir el dashboard (`streamlit run dashboard/app.py`) y qué
  muestra.

## Criterios de aceptación

- [x] ≥4 KPIs visibles arriba con `st.metric`.
- [x] ≥4 gráficos Plotly que cubren los 4 ejes.
- [x] Gráfico temporal mensual de pedidos y entregas que responde a los filtros de año y estado.
- [x] ≥2 filtros interactivos (p. ej. año y estado).
- [x] Carga de CSV con `@st.cache_data`.
- [x] Mensaje claro si faltan los CSV.
