"""Pruebas de agregaciones del dashboard."""

import subprocess
import sys

import pandas as pd

from dashboard import app


def test_revenue_map_aligns_filtered_amounts_with_brazilian_states():
    figure = app.revenue_map(pd.Series({"SP": 250.50, "RJ": 0.0}))
    background, revenue, country_outline = figure.data

    assert len(set(background.locations)) == 27
    assert set(revenue.locations) <= set(background.locations)
    assert dict(zip(revenue.locations, revenue.z, strict=True)) == {"SP": 250.50, "RJ": 0.0}
    assert revenue.featureidkey == "properties.uf"
    assert list(revenue.text) == ["São Paulo", "Rio de Janeiro"]
    assert country_outline.type == "scattergeo"
    assert country_outline.mode == "lines"
    assert max(lon for lon in country_outline.lon if lon is not None) > -36
    assert min(lon for lon in country_outline.lon if lon is not None) < -73
    assert figure.layout.geo.fitbounds == "geojson"


def test_table_selector_includes_all_csv_datasets():
    assert set(app.TABLE_DATASETS.values()) == set(app.DATASETS)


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


def test_table_rows_orders_uses_year_and_customer_state():
    orders = pd.DataFrame(
        {
            "order_id": ["1", "2", "3"],
            "estado": ["SP", "SP", "RJ"],
            "fecha_compra": pd.to_datetime(
                ["2017-12-01", "2018-02-01", "2018-02-02"]
            ),
        }
    )

    table = app.table_rows(app.ORDERS, {app.ORDERS: orders}, 2018, "SP")

    assert table["order_id"].tolist() == ["2"]


def test_table_rows_customers_filters_by_last_purchase():
    customers = pd.DataFrame(
        {
            "customer_unique_id": ["c1", "c2", "c3"],
            "estado": ["SP", "SP", "RJ"],
            "ultima_compra": pd.to_datetime(
                ["2017-12-01", "2018-02-01", "2018-02-02"]
            ),
            "pedidos": [2, 1, 3],
        }
    )

    table = app.table_rows(app.CUSTOMERS, {app.CUSTOMERS: customers}, 2018, "SP")

    assert table["customer_unique_id"].tolist() == ["c2"]
    assert table["pedidos"].tolist() == [1]


def test_table_rows_dashboard_aggregates_use_year_and_customer_state():
    sellers = pd.DataFrame(
        {
            "seller_id": ["s1", "s1", "s2"],
            "anio": [2017, 2018, 2018],
            "estado": ["SP", "SP", "RJ"],
            "ingresos": [100.0, 50.0, 200.0],
        }
    )

    table = app.table_rows(
        "vendedores_dashboard", {"vendedores_dashboard": sellers}, 2018, "SP"
    )

    assert table.to_dict("records") == [
        {"seller_id": "s1", "anio": 2018, "estado": "SP", "ingresos": 50.0}
    ]


def test_table_rows_product_and_business_seller_tables_remain_historical():
    products = pd.DataFrame({"product_id": ["p1", "p2"]})
    sellers = pd.DataFrame({"seller_id": ["s1", "s2"]})
    data = {"catalogo_productos": products, "vendedores": sellers}

    assert app.table_rows("catalogo_productos", data, 2018, "SP").equals(products)
    assert app.table_rows("vendedores", data, 2018, "SP").equals(sellers)


def test_table_csv_bytes_preserves_contract_dates_and_nullable_boolean():
    table = pd.DataFrame(
        {
            "order_id": ["1", "2", "3"],
            "fecha_compra": pd.to_datetime(
                ["2018-01-02", "2018-01-03", "2018-01-04"]
            ),
            "con_retraso": pd.Series([True, False, pd.NA], dtype="boolean"),
        }
    )

    content = app.table_csv_bytes(table)
    text = content.decode("utf-8")

    assert not content.startswith(b"\xef\xbb\xbf")
    assert text.splitlines() == [
        "order_id,fecha_compra,con_retraso",
        "1,2018-01-02,1",
        "2,2018-01-03,0",
        "3,2018-01-04,",
    ]


def test_run_etl_executes_main_script_from_repository_root(monkeypatch, tmp_path):
    calls = {}

    def fake_run(args, **kwargs):
        calls["args"] = args
        calls["kwargs"] = kwargs
        return subprocess.CompletedProcess(args, 0, stdout="ok", stderr="")

    monkeypatch.setattr(app.subprocess, "run", fake_run)

    result = app.run_etl(tmp_path)

    assert result.returncode == 0
    assert calls["args"] == [sys.executable, str(tmp_path / "main.py")]
    assert calls["kwargs"]["cwd"] == tmp_path
    assert calls["kwargs"]["capture_output"] is True
    assert calls["kwargs"]["text"] is True


def test_run_etl_propagates_failure_output(monkeypatch, tmp_path):
    def fake_run(args, **kwargs):
        return subprocess.CompletedProcess(
            args, 1, stdout="", stderr="Error en el ETL"
        )

    monkeypatch.setattr(app.subprocess, "run", fake_run)

    result = app.run_etl(tmp_path)

    assert result.returncode == 1
    assert "Error en el ETL" in result.stderr
