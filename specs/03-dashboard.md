# 03 · Especificación del dashboard

El dashboard vive en `dashboard/app.py` (Streamlit + Plotly) y **solo lee** los CSV de `output/`
generados por el ETL. No consulta MySQL ni escribe datos.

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
| Tiempo | Evolución temporal de pedidos/pagos/tiempos de entrega. |
| Vendedores/categorías | Top vendedores y/o categorías por ingresos o volumen. |

Implementados los cuatro ejes en `dashboard/app.py`:

- **Tiempo:** evolución mensual (por `fecha_compra`) del número de pedidos y de la facturación
  entregada, más los días medios de entrega.
- **Vendedores/categorías:** top 10 por ingresos. El filtro de **estado** afecta a los vendedores;
  el de **año** no aplica a estos dos CSV porque el contrato no incluye fechas. Las categorías se
  agregan sobre el total.

## Filtros interactivos (mínimo 2)

En la barra lateral (`st.sidebar`). Propuesta: **año** y **estado**. Los filtros deben afectar a
KPIs y gráficos de forma coherente.

## Extras (opcionales)

- [ ] Tabla resumen ordenable y descargable.
- [ ] Mapa de Brasil con facturación por estado.
- [ ] Botón para re-ejecutar el ETL desde el dashboard.

## Documentación

- `dashboard/README.md` explica cómo abrir el dashboard (`streamlit run dashboard/app.py`) y qué
  muestra.

## Criterios de aceptación

- [ ] ≥4 KPIs visibles arriba con `st.metric`.
- [x] ≥4 gráficos Plotly que cubren los 4 ejes.
- [ ] ≥2 filtros interactivos (p. ej. año y estado).
- [ ] Carga de CSV con `@st.cache_data`.
- [ ] Mensaje claro si faltan los CSV.
