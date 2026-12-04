"""Pruebas de agregaciones del dashboard."""

import pandas as pd

from dashboard import app


def test_revenue_map_aligns_filtered_amounts_with_brazilian_states():
    figure = app.revenue_map(pd.Series({"SP": 250.50, "RJ": 0.0}))
    background, revenue = figure.data

    assert len(set(background.locations)) == 27
    assert set(revenue.locations) <= set(background.locations)
    assert dict(zip(revenue.locations, revenue.z, strict=True)) == {"SP": 250.50, "RJ": 0.0}
    assert revenue.featureidkey == "properties.uf"
    assert list(revenue.text) == ["São Paulo", "Rio de Janeiro"]


def test_monthly_order_delivery_counts_uses_purchase_and_delivery_dates():
    orders = pd.DataFrame(
        {
            "order_id": ["1", "2", "3"],
            "estado": ["SP", "RJ", "SP"],
            "order_status": ["delivered", "canceled", "delivered"],
            "fecha_compra": pd.to_datetime(
                ["2018-01-02", "2018-01-25", "2018-03-01"]
            ),
            "fecha_entrega": pd.to_datetime(
                ["2018-02-04", None, "2018-03-04"]
            ),
        }
    )

    filtered = app.filter_rows(orders, "fecha_compra", 2018, "SP")
    monthly = app.monthly_order_delivery_counts(filtered)

    assert monthly.to_dict("list") == {
        "mes": ["2018-01", "2018-02", "2018-03"],
        "pedidos": [1, 0, 1],
        "entregas": [0, 1, 1],
    }


def test_monthly_order_delivery_counts_empty_input():
    empty = pd.DataFrame(
        {
            "fecha_compra": pd.Series(dtype="datetime64[ns]"),
            "fecha_entrega": pd.Series(dtype="datetime64[ns]"),
            "order_status": pd.Series(dtype="string"),
        }
    )

    assert app.monthly_order_delivery_counts(empty).empty


def test_filter_sales_rows_applies_year_and_customer_state():
    sales = pd.DataFrame(
        {
            "seller_id": ["s1", "s1", "s2"],
            "anio": [2017, 2018, 2018],
            "estado": ["SP", "SP", "RJ"],
            "ingresos": [100.0, 50.0, 200.0],
        }
    )

    filtered = app.filter_sales_rows(sales, 2018, "SP")

    assert filtered.to_dict("records") == [
        {"seller_id": "s1", "anio": 2018, "estado": "SP", "ingresos": 50.0}
    ]


def test_top_revenue_aggregates_by_category_and_limits_results():
    sales = pd.DataFrame(
        {
            "categoria": ["a", "a", "b", "c"],
            "ingresos": [10.0, 15.0, 20.0, 5.0],
        }
    )

    top = app.top_revenue(sales, "categoria", limit=2)

    assert top.to_dict() == {"b": 20.0, "a": 25.0}
