from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "output"
CUSTOMERS = "clientes_actividad"
ORDERS = "entregas_retrasos"
PRODUCTS = "catalogo_productos"
SELLERS = "vendedores"
DATASETS = {
    CUSTOMERS: (
        {"customer_unique_id": "string", "estado": "string", "ciudad": "string"},
        ("primera_compra", "ultima_compra"),
    ),
    "catalogo_productos": ({"product_id": "string", "categoria": "string"}, ()),
    "vendedores": ({"seller_id": "string", "estado": "string", "ciudad": "string"}, ()),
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


def monthly_evolution(orders: pd.DataFrame) -> pd.DataFrame:
    """Agrupa los pedidos por mes de compra para el gráfico temporal."""
    columns = ["mes", "pedidos", "facturacion", "dias_entrega_medio"]
    frame = orders.dropna(subset=["fecha_compra"]).copy()
    if frame.empty:
        return pd.DataFrame(columns=columns)
    frame["mes"] = frame["fecha_compra"].dt.to_period("M").dt.to_timestamp()
    pedidos = frame.groupby("mes")["order_id"].nunique()
    delivered = frame.loc[frame["order_status"].eq("delivered")]
    facturacion = delivered.groupby("mes")["total_pagado"].sum()
    dias = frame.groupby("mes")["dias_entrega"].mean()
    serie = pd.DataFrame(
        {"pedidos": pedidos, "facturacion": facturacion, "dias_entrega_medio": dias}
    )
    serie["facturacion"] = serie["facturacion"].fillna(0.0)
    return serie.reset_index().sort_values("mes", kind="stable").reset_index(drop=True)


def top_sellers(
    sellers: pd.DataFrame, limit: int = 10, state: str | None = None
) -> pd.DataFrame:
    """Devuelve los vendedores con más ingresos, filtrables por estado."""
    frame = sellers
    if state is not None:
        frame = frame.loc[frame["estado"].eq(state)]
    frame = frame.dropna(subset=["seller_id", "ingresos"])
    return (
        frame.sort_values("ingresos", ascending=False, kind="stable")
        .head(limit)
        .reset_index(drop=True)
    )


def category_revenue(products: pd.DataFrame, limit: int = 10) -> pd.DataFrame:
    """Suma los ingresos por categoría y devuelve las de mayor facturación."""
    frame = products.dropna(subset=["categoria", "ingresos"])
    grouped = (
        frame.groupby("categoria")["ingresos"]
        .sum()
        .sort_values(ascending=False, kind="stable")
        .head(limit)
    )
    return grouped.reset_index()


def show_time_chart(orders: pd.DataFrame) -> None:
    """Dibuja la evolución mensual de pedidos, facturación y tiempos de entrega."""
    st.subheader("Evolución temporal")
    st.caption("Pedidos, facturación entregada y días medios de entrega por mes de compra.")
    serie = monthly_evolution(orders)
    if serie.empty:
        st.info("Sin datos para los filtros seleccionados.")
        return
    figure = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.14,
        subplot_titles=("Pedidos y facturación entregada", "Días medios de entrega"),
        specs=[[{"secondary_y": True}], [{}]],
    )
    figure.add_trace(
        go.Bar(x=serie["mes"], y=serie["pedidos"], name="Pedidos"),
        row=1,
        col=1,
        secondary_y=False,
    )
    figure.add_trace(
        go.Scatter(
            x=serie["mes"],
            y=serie["facturacion"],
            mode="lines+markers",
            name="Facturación entregada",
        ),
        row=1,
        col=1,
        secondary_y=True,
    )
    figure.add_trace(
        go.Scatter(
            x=serie["mes"],
            y=serie["dias_entrega_medio"],
            mode="lines+markers",
            name="Días medios de entrega",
        ),
        row=2,
        col=1,
    )
    figure.update_layout(separators=",.", legend_title_text="Serie")
    figure.update_yaxes(title_text="Pedidos", row=1, col=1, secondary_y=False)
    figure.update_yaxes(
        title_text="Facturación (R$)",
        tickprefix="R$ ",
        tickformat=",.2f",
        row=1,
        col=1,
        secondary_y=True,
    )
    figure.update_yaxes(title_text="Días", row=2, col=1)
    st.plotly_chart(figure)


def show_sellers_categories(
    sellers: pd.DataFrame, products: pd.DataFrame, state: str | None
) -> None:
    """Dibuja el top de vendedores y de categorías por ingresos."""
    st.subheader("Top vendedores y categorías")
    st.caption(
        "El estado filtra los vendedores; el año no se aplica porque estos CSV no tienen "
        "fecha. Las categorías se calculan sobre el total."
    )
    seller_frame = top_sellers(sellers, state=state)
    category_frame = category_revenue(products)
    left, right = st.columns(2)
    with left:
        st.markdown("**Vendedores por ingresos**")
        if seller_frame.empty:
            st.info("Sin datos para los filtros seleccionados.")
        else:
            ranking = seller_frame.iloc[::-1]
            figure = go.Figure(
                go.Bar(
                    x=ranking["ingresos"],
                    y=ranking["seller_id"],
                    orientation="h",
                    name="Ingresos",
                )
            )
            figure.update_layout(
                separators=",.",
                xaxis_title="Ingresos (R$)",
                yaxis_title="Vendedor",
                xaxis_tickprefix="R$ ",
                xaxis_tickformat=",.2f",
            )
            st.plotly_chart(figure)
    with right:
        st.markdown("**Categorías por ingresos**")
        if category_frame.empty:
            st.info("Sin datos para los filtros seleccionados.")
        else:
            ranking = category_frame.iloc[::-1]
            figure = go.Figure(
                go.Bar(
                    x=ranking["ingresos"],
                    y=ranking["categoria"],
                    orientation="h",
                    name="Ingresos",
                )
            )
            figure.update_layout(
                separators=",.",
                xaxis_title="Ingresos (R$)",
                yaxis_title="Categoría",
                xaxis_tickprefix="R$ ",
                xaxis_tickformat=",.2f",
            )
            st.plotly_chart(figure)


def main() -> None:
    st.set_page_config(page_title="Olist", layout="wide")
    st.title("Olist")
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
        figure = go.Figure(go.Bar(x=distribution.index.tolist(), y=distribution.tolist()))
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
            go.Bar(x=revenue_by_state.index.tolist(), y=revenue_by_state.tolist())
        )
        figure.update_layout(
            separators=",.",
            xaxis_title="Estado del cliente",
            yaxis_title="Facturación (R$)",
            yaxis_tickprefix="R$ ",
            yaxis_tickformat=",.2f",
        )
        st.plotly_chart(figure)
    show_time_chart(filtered_orders)
    show_sellers_categories(data[SELLERS], data[PRODUCTS], state)


if __name__ == "__main__":
    main()
