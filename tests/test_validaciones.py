"""Tests de las validaciones reutilizables del grano y del ETL."""

import pandas as pd
import pytest
from sqlalchemy import create_engine, text

from src import olist_ETL, validaciones


def test_validar_clave_ok():
    df = pd.DataFrame({"order_id": ["1", "2"]})
    validaciones.validar_clave(df, "order_id", "entregas_retrasos")


def test_validar_clave_falla_si_no_existe():
    with pytest.raises(ValueError, match="no está en el resultado"):
        validaciones.validar_clave(pd.DataFrame({"x": [1]}), "order_id", "entregas_retrasos")


def test_validar_clave_falla_con_nulos():
    df = pd.DataFrame({"order_id": ["1", None]})
    with pytest.raises(ValueError, match="valores nulos"):
        validaciones.validar_clave(df, "order_id", "entregas_retrasos")


def test_validar_clave_falla_con_duplicados():
    df = pd.DataFrame({"order_id": ["1", "1"]})
    with pytest.raises(ValueError, match="duplicados"):
        validaciones.validar_clave(df, "order_id", "entregas_retrasos")


def test_validar_clave_compuesta_ok():
    df = pd.DataFrame(
        {
            "seller_id": ["s1", "s1"],
            "anio": [2017, 2018],
            "estado": ["SP", "SP"],
        }
    )
    validaciones.validar_clave(
        df, ["seller_id", "anio", "estado"], "vendedores_dashboard"
    )


def test_validar_clave_compuesta_falla_con_duplicados():
    df = pd.DataFrame(
        {
            "seller_id": ["s1", "s1"],
            "anio": [2018, 2018],
            "estado": ["SP", "SP"],
        }
    )
    with pytest.raises(ValueError, match="combinaciones duplicadas"):
        validaciones.validar_clave(
            df, ["seller_id", "anio", "estado"], "vendedores_dashboard"
        )


def test_validar_clave_compuesta_falla_con_nulos():
    df = pd.DataFrame(
        {"categoria": ["cama", None], "anio": [2017, 2018], "estado": ["SP", "RJ"]}
    )
    with pytest.raises(ValueError, match="valores nulos"):
        validaciones.validar_clave(
            df, ["categoria", "anio", "estado"], "categorias_dashboard"
        )


def test_validar_recuento_ok():
    validaciones.validar_recuento("entregas_retrasos", 99441, 99441)


def test_validar_recuento_falla():
    with pytest.raises(ValueError, match="Recuento inesperado"):
        validaciones.validar_recuento("entregas_retrasos", 10, 12)


def test_validar_facturacion_dentro_de_tolerancia():
    validaciones.validar_facturacion("catalogo_productos", 100.0, 100.005)


def test_validar_facturacion_fuera_de_tolerancia():
    with pytest.raises(ValueError, match="Facturación incoherente"):
        validaciones.validar_facturacion("catalogo_productos", 100.0, 100.02)


def test_validar_facturacion_trata_nulos_como_cero():
    validaciones.validar_facturacion("entregas_retrasos", float("nan"), 0)


def test_fetch_scalar_sqlite():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE pagos (importe REAL)"))
        connection.execute(text("INSERT INTO pagos VALUES (10.5), (2.5)"))
    try:
        assert olist_ETL.fetch_scalar(engine, "SELECT COALESCE(SUM(importe), 0) FROM pagos") == 13.0
    finally:
        engine.dispose()


def test_dataset_total_suma_la_columna():
    df = pd.DataFrame({"gasto_total": [1.5, 2.5]})
    assert olist_ETL.dataset_total(df, "clientes_actividad") == 4.0


def test_dataset_total_falla_si_falta_la_columna():
    with pytest.raises(ValueError, match="Falta la columna de facturación"):
        olist_ETL.dataset_total(pd.DataFrame({"x": [1]}), "clientes_actividad")


def test_run_etl_aborta_si_la_clave_tiene_duplicados(monkeypatch):
    df = pd.DataFrame({"customer_unique_id": ["a", "a"]})
    monkeypatch.setattr(olist_ETL, "run_query", lambda engine, name: df)
    with pytest.raises(ValueError, match="duplicados"):
        olist_ETL.run_etl(engine=object())


def test_run_etl_aborta_si_el_recuento_no_cuadra(monkeypatch):
    df = pd.DataFrame({"customer_unique_id": ["a", "b"], "gasto_total": [1.0, 2.0]})
    monkeypatch.setattr(olist_ETL, "run_query", lambda engine, name: df)
    monkeypatch.setattr(olist_ETL, "fetch_scalar", lambda engine, query: 999)
    with pytest.raises(ValueError, match="Recuento inesperado"):
        olist_ETL.run_etl(engine=object())


def test_run_etl_aborta_si_la_facturacion_no_cuadra(monkeypatch):
    df = pd.DataFrame({"customer_unique_id": ["a"], "gasto_total": [10.0]})
    monkeypatch.setattr(olist_ETL, "run_query", lambda engine, name: df)
    valores = iter([1, 999.0])
    monkeypatch.setattr(olist_ETL, "fetch_scalar", lambda engine, query: next(valores))
    with pytest.raises(ValueError, match="Facturación incoherente"):
        olist_ETL.run_etl(engine=object())
