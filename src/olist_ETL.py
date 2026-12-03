"""ETL de Olist: extrae, valida, transforma y exporta los datasets a CSV."""

from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from src import config

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "output"
QUERIES_DIR = Path(__file__).resolve().parents[1] / "queries"

DATE_COLUMNS = frozenset(
    {
        "primera_compra",
        "ultima_compra",
        "fecha_compra",
        "fecha_entrega",
        "fecha_estimada",
    }
)

BOOLEAN_COLUMNS = frozenset({"con_retraso"})

DATASETS: dict[str, dict] = {
    "clientes_actividad": {
        "query": "clientes_actividad.sql",
        "file": "clientes_actividad.csv",
        "grain": "customer_unique_id",
        "columns": [
            "customer_unique_id",
            "pedidos",
            "gasto_total",
            "ticket_medio",
            "primera_compra",
            "ultima_compra",
            "recencia_dias",
            "estado",
            "ciudad",
        ],
    },
    "catalogo_productos": {
        "query": "catalogo_productos.sql",
        "file": "catalogo_productos.csv",
        "grain": "product_id",
        "columns": [
            "product_id",
            "categoria",
            "unidades_vendidas",
            "ingresos",
            "precio_medio",
            "pedidos",
        ],
    },
    "vendedores": {
        "query": "vendedores.sql",
        "file": "vendedores.csv",
        "grain": "seller_id",
        "columns": [
            "seller_id",
            "estado",
            "ciudad",
            "ingresos",
            "pedidos",
            "ticket_medio",
            "productos",
            "valoracion_media",
        ],
    },
    "entregas_retrasos": {
        "query": "entregas_retrasos.sql",
        "file": "entregas_retrasos.csv",
        "grain": "order_id",
        "columns": [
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
        ],
    },
}


def load_query(name: str) -> str:
    """Lee el fichero SQL de un dataset desde queries/."""
    return (QUERIES_DIR / f"{name}.sql").read_text(encoding="utf-8")


def run_query(engine: Engine, name: str) -> pd.DataFrame:
    """Ejecuta la query SQL del dataset y devuelve el resultado como DataFrame."""
    query = load_query(name)
    return pd.read_sql(text(query), engine)


def validate_grain(name: str, df: pd.DataFrame, grain: str) -> None:
    """Valida la clave del grano: no nula y única."""
    if grain not in df.columns:
        raise ValueError(
            f"[{name}] La clave del grano '{grain}' no está en el resultado de la query."
        )
    if bool(df[grain].isna().any()):
        raise ValueError(f"[{name}] La clave del grano '{grain}' tiene valores nulos.")
    duplicates = int(df[grain].duplicated().sum())
    if duplicates:
        raise ValueError(
            f"[{name}] La clave del grano '{grain}' tiene {duplicates} valores duplicados."
        )


def transform(df: pd.DataFrame, dataset: str) -> pd.DataFrame:
    """Aplica la transformación mínima del contrato: fechas a datetime y booleanos a 0/1."""
    result = df.copy()
    for column in DATASETS[dataset]["columns"]:
        if column not in result.columns:
            continue
        series = result[column]
        if column in DATE_COLUMNS:
            result[column] = pd.to_datetime(series, errors="coerce")
        elif column in BOOLEAN_COLUMNS:
            result[column] = series.astype("Int64")
    return result


def export_dataset(df: pd.DataFrame, dataset: str, output_dir: Path = OUTPUT_DIR) -> Path:
    """Exporta el DataFrame del dataset a CSV según el contrato.

    - Codificación UTF-8 sin BOM, separador coma, fechas YYYY-MM-DD, nulos en campo vacío.
    - Orden determinista por la clave del grano.
    - Columnas en el orden definido por el contrato; falla si falta alguna.
    """
    spec = DATASETS[dataset]
    out = df.copy()
    missing = [column for column in spec["columns"] if column not in out.columns]
    if missing:
        raise ValueError(
            f"[{dataset}] Faltan columnas del contrato: {', '.join(missing)}"
        )
    out = out.loc[:, spec["columns"]]
    out = out.sort_values(by=spec["grain"])
    for column in spec["columns"]:
        if column in BOOLEAN_COLUMNS:
            out[column] = out[column].astype("Int64")
    path = output_dir / spec["file"]
    out.to_csv(
        path,
        index=False,
        encoding="utf-8",
        sep=",",
        date_format="%Y-%m-%d",
        lineterminator="\n",
    )
    return path


def run_etl(engine: Engine | None = None, output_dir: Path = OUTPUT_DIR) -> list[dict]:
    """Ejecuta el flujo ETL completo: extrae, valida, transforma y exporta cada dataset."""
    owns_engine = engine is None
    if engine is None:
        engine = config.get_engine()
    results: list[dict] = []
    try:
        for name, spec in DATASETS.items():
            df = run_query(engine, name)
            validate_grain(name, df, spec["grain"])
            df = transform(df, name)
            path = export_dataset(df, name, output_dir=output_dir)
            results.append(
                {
                    "dataset": name,
                    "file": spec["file"],
                    "rows": int(len(df)),
                    "path": str(path),
                }
            )
    finally:
        if owns_engine:
            engine.dispose()
    return results
