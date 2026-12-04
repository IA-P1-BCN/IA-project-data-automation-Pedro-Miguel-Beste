"""Tests del ETL: exportacion a CSV y validacion del grano."""

import pandas as pd
import pytest

from src import olist_ETL


def _entregas_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "order_id": ["2", "1"],
            "estado": ["RJ", "SP"],
            "order_status": ["canceled", "delivered"],
            "total_pagado": [None, 100.5],
            "fecha_compra": pd.to_datetime(["2018-02-02", "2018-01-01"]),
            "fecha_entrega": pd.to_datetime([None, "2018-01-05"]),
            "fecha_estimada": pd.to_datetime(["2018-02-20", "2018-01-09"]),
            "dias_entrega": pd.array([None, 4], dtype="Int64"),
            "dias_retraso": pd.array([None, -4], dtype="Int64"),
            "con_retraso": pd.array([None, 0], dtype="boolean"),
        }
    )


def _entregas_columns() -> list[str]:
    return [
        "order_id",
        "estado",
        "order_status",
        "total_pagado",
        "fecha_compra",
        "fecha_entrega",
        "fecha_estimada",
        "dias_entrega",
        "dias_retraso",
        "con_retraso",
    ]


def test_export_entregas_retrasos_respects_contract(tmp_path):
    path = olist_ETL.export_dataset(_entregas_df(), "entregas_retrasos", output_dir=tmp_path)

    raw = path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    text = path.read_text(encoding="utf-8")
    lines = [line for line in text.splitlines() if line]
    assert lines[0] == ",".join(_entregas_columns())
    assert lines[1].startswith("1,")
    assert lines[2].startswith("2,")
    assert "True" not in text and "False" not in text
    assert "2018-01-01" in text
    assert lines[1].split(",")[-1] == "0"


def test_export_dataset_empty_writes_header(tmp_path):
    empty = pd.DataFrame({column: pd.Series(dtype="string") for column in _entregas_columns()})
    path = olist_ETL.export_dataset(empty, "entregas_retrasos", output_dir=tmp_path)

    assert path.exists()
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line]
    assert len(lines) == 1


def test_validate_grain_ok():
    df = pd.DataFrame({"order_id": ["1", "2"]})
    olist_ETL.validate_grain("entregas_retrasos", df, "order_id")


def test_validate_grain_fails_on_null_key():
    df = pd.DataFrame({"order_id": ["1", None]})
    with pytest.raises(ValueError, match="valores nulos"):
        olist_ETL.validate_grain("entregas_retrasos", df, "order_id")


def test_validate_grain_fails_on_duplicates():
    df = pd.DataFrame({"order_id": ["1", "1"]})
    with pytest.raises(ValueError, match="duplicados"):
        olist_ETL.validate_grain("entregas_retrasos", df, "order_id")


def test_export_dataset_fails_on_missing_columns(tmp_path):
    df = _entregas_df().drop(columns=["con_retraso"])
    with pytest.raises(ValueError, match="Faltan columnas del contrato"):
        olist_ETL.export_dataset(df, "entregas_retrasos", output_dir=tmp_path)


def test_export_dashboard_sellers_sorts_by_composite_grain(tmp_path):
    df = pd.DataFrame(
        {
            "seller_id": ["s2", "s1", "s1"],
            "anio": [2017, 2018, 2017],
            "estado": ["RJ", "SP", "SP"],
            "ingresos": [30.0, 20.0, 10.0],
        }
    )

    path = olist_ETL.export_dataset(
        df, "vendedores_dashboard", output_dir=tmp_path
    )

    exported = pd.read_csv(path)
    assert exported[["seller_id", "anio", "estado"]].to_dict("records") == [
        {"seller_id": "s1", "anio": 2017, "estado": "SP"},
        {"seller_id": "s1", "anio": 2018, "estado": "SP"},
        {"seller_id": "s2", "anio": 2017, "estado": "RJ"},
    ]

def test_run_etl_informa_del_progreso(monkeypatch, tmp_path):
    monkeypatch.setattr(
        olist_ETL,
        "DATASETS",
        {"clientes_actividad": olist_ETL.DATASETS["clientes_actividad"]},
    )
    df = pd.DataFrame({"customer_unique_id": ["a"], "gasto_total": [1.0]})
    monkeypatch.setattr(olist_ETL, "run_query", lambda engine, name: df)
    monkeypatch.setattr(olist_ETL, "fetch_scalar", lambda engine, query: 1)
    monkeypatch.setattr(
        olist_ETL,
        "export_dataset",
        lambda data, name, output_dir: tmp_path / "clientes_actividad.csv",
    )

    mensajes: list[str] = []
    resultados = olist_ETL.run_etl(
        engine=object(), output_dir=tmp_path, on_progress=mensajes.append
    )

    assert len(resultados) == 1
    assert mensajes[0] == "[1/1] clientes_actividad: extrayendo y validando..."
    assert mensajes[-1] == "[1/1] clientes_actividad: 1 filas -> clientes_actividad.csv"
