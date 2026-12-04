"""Tests de las transformaciones del dashboard (sin levantar Streamlit)."""

import pandas as pd
import pytest

from dashboard import app


def _orders() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "order_id": ["1", "2", "3", "4"],
            "order_status": ["delivered", "delivered", "canceled", "delivered"],
            "total_pagado": [100.0, 50.0, 30.0, 25.0],
            "fecha_compra": pd.to_datetime(
                ["2018-01-05", "2018-01-20", "2018-02-01", "2018-02-10"]
            ),
            "dias_entrega": pd.array([4, 6, None, 8], dtype="Int64"),
        }
    )


def test_monthly_evolution_agrega_por_mes():
    serie = app.monthly_evolution(_orders())
    assert list(serie["mes"]) == [
        pd.Timestamp("2018-01-01"),
        pd.Timestamp("2018-02-01"),
    ]
    assert list(serie["pedidos"]) == [2, 2]
    assert list(serie["facturacion"]) == [150.0, 25.0]
    assert serie["dias_entrega_medio"].iloc[0] == pytest.approx(5.0)
    assert serie["dias_entrega_medio"].iloc[1] == pytest.approx(8.0)


def test_monthly_evolution_sin_filas():
    vacio = pd.DataFrame(
        columns=[
            "order_id",
            "order_status",
            "total_pagado",
            "fecha_compra",
            "dias_entrega",
        ]
    )
    serie = app.monthly_evolution(vacio)
    assert serie.empty
    assert list(serie.columns) == [
        "mes",
        "pedidos",
        "facturacion",
        "dias_entrega_medio",
    ]


def test_top_sellers_ordena_filtra_y_limita():
    sellers = pd.DataFrame(
        {
            "seller_id": ["a", "b", "c", "d"],
            "estado": ["SP", "SP", "RJ", "SP"],
            "ingresos": [10.0, 30.0, 50.0, 20.0],
        }
    )
    top = app.top_sellers(sellers, limit=2, state="SP")
    assert list(top["seller_id"]) == ["b", "d"]
    assert list(top["ingresos"]) == [30.0, 20.0]


def test_top_sellers_sin_filtro_de_estado():
    sellers = pd.DataFrame(
        {
            "seller_id": ["a", "b", "c"],
            "estado": ["SP", "RJ", "SP"],
            "ingresos": [10.0, 30.0, 20.0],
        }
    )
    top = app.top_sellers(sellers, limit=2)
    assert list(top["seller_id"]) == ["b", "c"]


def test_category_revenue_agrega_y_ordena():
    products = pd.DataFrame(
        {
            "product_id": ["p1", "p2", "p3"],
            "categoria": ["muebles", "muebles", "deporte"],
            "ingresos": [10.0, 15.0, 30.0],
        }
    )
    top = app.category_revenue(products, limit=2)
    assert list(top["categoria"]) == ["deporte", "muebles"]
    assert list(top["ingresos"]) == [30.0, 25.0]


def test_category_revenue_ignora_categorias_nulas():
    products = pd.DataFrame(
        {
            "product_id": ["p1", "p2"],
            "categoria": [None, "deporte"],
            "ingresos": [10.0, 5.0],
        }
    )
    top = app.category_revenue(products)
    assert list(top["categoria"]) == ["deporte"]
