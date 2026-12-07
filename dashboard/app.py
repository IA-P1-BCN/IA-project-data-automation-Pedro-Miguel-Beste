import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

REPO_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = REPO_ROOT / "output"
CUSTOMERS = "clientes_actividad"
ORDERS = "entregas_retrasos"
TABLE_DATASETS = {
    "Pedidos": ORDERS,
    "Clientes": CUSTOMERS,
    "Productos": "catalogo_productos",
    "Vendedores": "vendedores",
    "Ranking de vendedores": "vendedores_dashboard",
    "Ranking de categorías": "categorias_dashboard",
}
UNFILTERED_TABLES = frozenset({"catalogo_productos", "vendedores"})
DATASETS = {
    CUSTOMERS: (
        {"customer_unique_id": "string", "estado": "string", "ciudad": "string"},
        ("primera_compra", "ultima_compra"),
    ),
    "catalogo_productos": ({"product_id": "string", "categoria": "string"}, ()),
    "vendedores": ({"seller_id": "string", "estado": "string", "ciudad": "string"}, ()),
    "vendedores_dashboard": (
        {"seller_id": "string", "anio": "int64", "estado": "string", "ingresos": "float64"},
        (),
    ),
    "categorias_dashboard": (
        {
            "categoria": "string",
            "anio": "int64",
            "estado": "string",
            "ingresos": "float64",
            "unidades_vendidas": "int64",
        },
        (),
    ),
    ORDERS: (
        {
            "order_id": "string",
            "estado": "string",
            "order_status": "string",
            "total_pagado": "float64",
            "dias_entrega": "Int64",
            "dias_retraso": "Int64",
            "con_retraso": "Int64",
        },
        ("fecha_compra", "fecha_entrega", "fecha_estimada"),
    ),
}


@st.cache_data(show_spinner=False)
def load_csv(path: Path, modified_ns: int, size: int) -> pd.DataFrame:
    dtypes, dates = DATASETS[path.stem]
    frame = pd.read_csv(path, dtype=dtypes, keep_default_na=False, na_values=[""])
    for column in dates:
        frame[column] = pd.to_datetime(frame[column], format="%Y-%m-%d").astype("datetime64[ns]")
    if path.stem == ORDERS:
        frame["con_retraso"] = frame["con_retraso"].astype("boolean")
    return frame


def format_brl(amount: float) -> str:
    integer_part, decimal_part = f"{amount:,.2f}".split(".")
    return f"R$ {integer_part.replace(',', '.')},{decimal_part}"


def revenue_map(revenue_by_state: pd.Series) -> go.Figure:
    map_data = Path(__file__).with_name("data")
    boundaries = json.loads((map_data / "brasil-uf.geojson").read_text(encoding="utf-8"))
    # La proyección esférica de Plotly usa el orden de vértices inverso al GeoJSON de IBGE.
    for feature in boundaries["features"]:
        geometry = feature["geometry"]
        coordinates = geometry["coordinates"]
        polygons = [coordinates] if geometry["type"] == "Polygon" else coordinates
        for polygon in polygons:
            for ring in polygon:
                ring.reverse()
    brazil = json.loads((map_data / "brasil-contorno.geojson").read_text(encoding="utf-8"))
    outline_lon = []
    outline_lat = []
    for polygon in brazil["features"][0]["geometry"]["coordinates"]:
        lon, lat = zip(*polygon[0], strict=True)
        outline_lon.extend((*lon, None))
        outline_lat.extend((*lat, None))
    names = {
        feature["properties"]["uf"]: feature["properties"]["nombre"]
        for feature in boundaries["features"]
    }
    revenue_by_state = revenue_by_state.loc[revenue_by_state.index.isin(names)]
    figure = go.Figure()
    figure.add_choropleth(
        geojson=boundaries,
        featureidkey="properties.uf",
        locations=list(names),
        z=[0] * len(names),
        zmin=0,
        zmax=1,
        colorscale=[[0, "#CBD5E1"], [1, "#CBD5E1"]],
        marker_line_color="#64748B",
        marker_line_width=0.6,
        showscale=False,
        hoverinfo="skip",
    )
    figure.add_choropleth(
        geojson=boundaries,
        featureidkey="properties.uf",
        locations=revenue_by_state.index.tolist(),
        z=revenue_by_state.tolist(),
        zmin=0,
        colorscale="Blues",
        marker_line_color="#64748B",
        marker_line_width=0.6,
        text=[names[state] for state in revenue_by_state.index],
        customdata=[format_brl(amount) for amount in revenue_by_state],
        hovertemplate="<b>%{text} (%{location})</b><br>%{customdata}<extra></extra>",
        colorbar=dict(
            title="Facturación (R$)",
            orientation="h",
            x=0.5,
            y=-0.08,
            len=0.42,
            thickness=14,
            tickprefix="R$ ",
            tickformat=",.0f",
        ),
    )
    figure.add_scattergeo(
        lon=outline_lon,
        lat=outline_lat,
        mode="lines",
        line=dict(color="#172B4D", width=2.5),
        hoverinfo="skip",
        showlegend=False,
    )
    figure.update_geos(fitbounds="geojson", visible=False, projection_type="mercator")
    figure.update_layout(
        separators=",.",
        margin=dict(l=12, r=12, t=10, b=76),
        height=560,
        hoverlabel=dict(bgcolor="#FFFFFF", font_color="#172B4D", font_size=15),
    )
    return figure


def show_metrics(filtered_orders: pd.DataFrame, orders_csv_empty: bool) -> None:
    labels = ("Facturación total", "Pedidos realizados", "Ticket medio", "% de entregas con retraso")
    values = ("Sin datos",) * len(labels)
    if not orders_csv_empty:
        paid = filtered_orders.loc[
            filtered_orders["order_status"].eq("delivered"), "total_pagado"
        ].dropna()
        late = filtered_orders["con_retraso"].dropna()
        values = (
            format_brl(paid.sum()),
            str(filtered_orders["order_id"].nunique()),
            format_brl(paid.mean()) if not paid.empty else "Sin datos",
            f"{late.mean():.1%}".replace(".", ",").replace("%", " %")
            if not late.empty
            else "Sin datos",
        )
    for column, label, value in zip(st.columns(len(labels)), labels, values, strict=True):
        column.metric(label, value)


def filter_rows(
    frame: pd.DataFrame, date_column: str, year: int | None, state: str | None
) -> pd.DataFrame:
    if year is not None:
        frame = frame.loc[frame[date_column].dt.year.eq(year)]
    if state is not None:
        frame = frame.loc[frame["estado"].eq(state)]
    return frame


def monthly_order_delivery_counts(orders: pd.DataFrame) -> pd.DataFrame:
    """Cuenta compras por mes de compra y entregas por mes de entrega efectiva."""
    columns = ["mes", "pedidos", "entregas"]
    if orders.empty:
        return pd.DataFrame(columns=columns)

    monthly_orders = (
        orders.assign(mes=orders["fecha_compra"].dt.to_period("M"))
        .groupby("mes")
        .size()
    )
    delivered = orders.loc[orders["order_status"].eq("delivered")].dropna(
        subset=["fecha_entrega"]
    )
    monthly_deliveries = (
        delivered.assign(mes=delivered["fecha_entrega"].dt.to_period("M"))
        .groupby("mes")
        .size()
    )
    periods = monthly_orders.index.union(monthly_deliveries.index)
    if periods.empty:
        return pd.DataFrame(columns=columns)
    all_months = pd.period_range(periods.min(), periods.max(), freq="M")
    return pd.DataFrame(
        {
            "mes": all_months.strftime("%Y-%m"),
            "pedidos": monthly_orders.reindex(all_months, fill_value=0).to_numpy(),
            "entregas": monthly_deliveries.reindex(all_months, fill_value=0).to_numpy(),
        }
    )


def filter_sales_rows(
    frame: pd.DataFrame, year: int | None, state: str | None
) -> pd.DataFrame:
    if year is not None:
        frame = frame.loc[frame["anio"].eq(year)]
    if state is not None:
        frame = frame.loc[frame["estado"].eq(state)]
    return frame


def top_revenue(frame: pd.DataFrame, dimension: str, limit: int = 10) -> pd.Series:
    return (
        frame.groupby(dimension)["ingresos"]
        .sum()
        .sort_values(ascending=False, kind="stable")
        .head(limit)
    )


def table_rows(
    dataset: str,
    data: dict[str, pd.DataFrame],
    year: int | None,
    state: str | None,
) -> pd.DataFrame:
    frame = data[dataset]
    if dataset == ORDERS:
        return filter_rows(frame, "fecha_compra", year, state)
    if dataset == CUSTOMERS:
        return filter_rows(frame, "ultima_compra", year, state)
    if dataset in {"vendedores_dashboard", "categorias_dashboard"}:
        return filter_sales_rows(frame, year, state)
    return frame


def table_filter_note(dataset: str) -> str:
    if dataset == CUSTOMERS:
        return (
            "Año y estado seleccionan clientes por su última compra; "
            "las métricas mostradas corresponden a su histórico."
        )
    if dataset in UNFILTERED_TABLES:
        return (
            "Este dataset está agregado para todo el período y no contiene año ni estado del cliente; "
            "los filtros globales no aplican."
        )
    return "La tabla refleja los filtros globales de año y estado del cliente."


def table_csv_bytes(frame: pd.DataFrame) -> bytes:
    export = frame.copy()
    if "con_retraso" in export.columns:
        export["con_retraso"] = export["con_retraso"].astype("Int64")
    return export.to_csv(
        index=False,
        date_format="%Y-%m-%d",
        lineterminator="\n",
    ).encode("utf-8")


def run_etl(root: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    """Ejecuta `main.py` en un subproceso para regenerar los CSV de `output/`."""
    return subprocess.run(
        [sys.executable, str(root / "main.py")],
        cwd=root,
        capture_output=True,
        text=True,
    )


def render_etl_controls() -> None:
    """Muestra en la barra lateral el botón que vuelve a ejecutar el ETL."""
    st.sidebar.subheader("Datos")
    st.sidebar.caption(
        "Regenera los CSV de `output/` ejecutando `main.py`. "
        "Requiere MySQL y las credenciales de `.env`."
    )
    if st.session_state.pop("etl_completed", False):
        st.sidebar.success("ETL completado. Datos recargados.")
    if not st.sidebar.button("Re-ejecutar ETL", use_container_width=True):
        return
    with st.spinner("Ejecutando ETL..."):
        result = run_etl()
    if result.returncode == 0:
        st.cache_data.clear()
        st.session_state["etl_completed"] = True
        st.rerun()
    output = f"{result.stdout or ''}{result.stderr or ''}".strip()
    st.sidebar.error(f"El ETL falló con código {result.returncode}.")
    if output:
        st.sidebar.code(output, language="text")


def main() -> None:
    st.set_page_config(page_title="Olist", layout="wide")
    st.html("""
        <style>
        [data-testid="stPlotlyChart"] {
            border: 1px solid rgba(100, 116, 139, 0.16);
            border-radius: 10px;
            box-shadow: 0 2px 6px rgba(21, 55, 99, 0.08);
        }
        </style>
    """)
    st.title("Olist")
    render_etl_controls()
    paths = [OUTPUT_DIR / f"{name}.csv" for name in DATASETS]
    try:
        missing = [path.name for path in paths if not path.is_file()]
        if missing:
            st.warning(f"Faltan los CSV: {', '.join(missing)}. Ejecuta `python main.py` para generarlos.")
            return
        data = {}
        for path in paths:
            metadata = path.stat()
            data[path.stem] = load_csv(path, metadata.st_mtime_ns, metadata.st_size)
    except FileNotFoundError:
        st.warning("Faltan archivos CSV. Ejecuta `python main.py` para generarlos.")
        return
    except (OSError, KeyError, ValueError) as error:
        st.error(f"No se pudieron cargar los CSV: {error}")
        return
    orders = data[ORDERS]
    years = sorted(orders["fecha_compra"].dt.year.dropna().astype(int).unique())
    states = sorted(orders["estado"].dropna().unique())
    year = st.sidebar.selectbox(
        "Año", [None, *years], format_func=lambda value: "Todos" if value is None else str(value)
    )
    st.sidebar.caption(
        "El año corresponde a la fecha de compra del pedido. "
        "En el gráfico de clientes se usa su última compra."
    )
    state = st.sidebar.selectbox(
        "Estado", [None, *states], format_func=lambda value: "Todos" if value is None else value
    )
    filtered_orders = filter_rows(orders, "fecha_compra", year, state)
    show_metrics(filtered_orders, orders_csv_empty=orders.empty)
    customers = filter_rows(data[CUSTOMERS], "ultima_compra", year, state)
    st.subheader("Pedidos por cliente")
    st.caption("El año y el estado del cliente corresponden a su pedido más reciente.")
    if customers.empty:
        st.info("Sin datos para los filtros seleccionados.")
    else:
        distribution = customers["pedidos"].value_counts().sort_index()
        figure = go.Figure(
            go.Bar(
                x=distribution.index.tolist(),
                y=distribution.tolist(),
                marker_color="#55A7E0",
                marker_line_color="#3A83B6",
                marker_line_width=1,
            )
        )
        figure.update_layout(
            xaxis_type="category",
            xaxis_title="N.º de pedidos del cliente",
            yaxis_title="N.º de clientes",
        )
        st.plotly_chart(figure)
    st.subheader("Facturación por estado" if state is None else f"Facturación en {state}")
    st.caption("El total de las barras puede ser menor que el KPI si hay pedidos sin estado.")
    paid_orders = filtered_orders.loc[filtered_orders["order_status"].eq("delivered")]
    revenue_by_state = (
        paid_orders.dropna(subset=["estado", "total_pagado"])
        .groupby("estado")["total_pagado"]
        .sum()
        .sort_values(ascending=False, kind="stable")
    )
    if revenue_by_state.empty:
        st.info("Sin datos para los filtros seleccionados.")
    else:
        figure = go.Figure(
            go.Bar(
                x=revenue_by_state.index.tolist(),
                y=revenue_by_state.tolist(),
                marker_color="#153763",
                marker_line_color="#102D51",
                marker_line_width=1,
            )
        )
        figure.update_layout(
            separators=",.",
            xaxis_title="Estado del cliente",
            yaxis_title="Facturación (R$)",
            yaxis_tickprefix="R$ ",
            yaxis_tickformat=",.2f",
        )
        st.plotly_chart(figure)

    st.subheader("Mapa de facturación de Brasil")
    st.caption(
        "Pasa el cursor sobre un estado coloreado para ver su nombre y su facturación. "
        "Los estados sin datos para la selección aparecen en gris."
    )
    if revenue_by_state.empty:
        st.info("Sin datos para los filtros seleccionados.")
    else:
        st.plotly_chart(revenue_map(revenue_by_state))

    st.subheader("Pedidos y entregas por mes")
    st.caption(
        "Los pedidos se agrupan por fecha de compra y las entregas por fecha efectiva. "
        "El filtro de año selecciona pedidos por fecha de compra."
    )
    monthly_activity = monthly_order_delivery_counts(filtered_orders)
    if monthly_activity.empty:
        st.info("Sin datos para los filtros seleccionados.")
    else:
        figure = go.Figure()
        figure.add_trace(
            go.Scatter(
                x=monthly_activity["mes"],
                y=monthly_activity["pedidos"],
                mode="lines+markers",
                name="Pedidos",
            )
        )
        figure.add_trace(
            go.Scatter(
                x=monthly_activity["mes"],
                y=monthly_activity["entregas"],
                mode="lines+markers",
                name="Entregas",
            )
        )
        figure.update_layout(
            xaxis_title="Mes",
            yaxis_title="Número de pedidos y entregas",
            xaxis_type="category",
        )
        st.plotly_chart(figure, use_container_width=True)

    sellers = filter_sales_rows(data["vendedores_dashboard"], year, state)
    categories = filter_sales_rows(data["categorias_dashboard"], year, state)

    st.subheader("Top 10 vendedores por ingresos")
    st.caption("Ingresos por artículos, sin flete. El estado corresponde al cliente.")
    top_sellers = top_revenue(sellers, "seller_id")
    if top_sellers.empty:
        st.info("Sin datos para los filtros seleccionados.")
    else:
        figure = go.Figure(
            go.Bar(
                x=top_sellers.index.tolist(),
                y=top_sellers.tolist(),
                marker_color="#416B9A",
                marker_line_color="#355982",
                marker_line_width=1,
            )
        )
        figure.update_layout(
            separators=",.",
            xaxis_title="Vendedor",
            yaxis_title="Ingresos (R$)",
            yaxis_tickprefix="R$ ",
            yaxis_tickformat=",.2f",
        )
        st.plotly_chart(figure, use_container_width=True)

    st.subheader("Top 10 categorías por ingresos")
    st.caption("Ingresos por artículos, sin flete. Las categorías nulas se muestran como «Sin categoría».")
    top_categories = top_revenue(categories, "categoria")
    if top_categories.empty:
        st.info("Sin datos para los filtros seleccionados.")
    else:
        figure = go.Figure(
            go.Bar(
                x=top_categories.index.tolist(),
                y=top_categories.tolist(),
                marker_color="#A9D7F5",
                marker_line_color="#649BC1",
                marker_line_width=1,
            )
        )
        figure.update_layout(
            xaxis_title="Categoría",
            yaxis_title="Ingresos (R$)",
            yaxis_tickprefix="R$ ",
            yaxis_tickformat=",.2f",
        )
        st.plotly_chart(figure, use_container_width=True)

    st.subheader("Tabla de datos")
    selected_label = st.selectbox("Dataset", list(TABLE_DATASETS))
    selected_dataset = TABLE_DATASETS[selected_label]
    table = table_rows(selected_dataset, data, year, state)
    st.caption(table_filter_note(selected_dataset))
    row_count = f"{len(table):,}".replace(",", ".")
    st.caption(f"{row_count} filas. Haz clic en una cabecera para ordenar.")
    if table.empty:
        st.info("Sin filas para mostrar con esta selección.")
    else:
        st.dataframe(table, hide_index=True, use_container_width=True)
    st.download_button(
        "Descargar tabla en CSV",
        data=table_csv_bytes(table),
        file_name=f"{selected_dataset}_tabla.csv",
        mime="text/csv",
        disabled=table.empty,
    )


if __name__ == "__main__":
    main()
