"""ETL de Olist: extrae, valida, transforma y exporta los datasets a CSV."""

from collections.abc import Callable
from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

from src import config, validaciones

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

ProgressCallback = Callable[[str], None]

DATASETS: dict[str, dict] = {
    "clientes_actividad": {
        "query": "clientes_actividad.sql",
        "file": "clientes_actividad.csv",
        "grain": "customer_unique_id",
        "count_query": "SELECT COUNT(DISTINCT customer_unique_id) FROM customers",
        "amount_column": "gasto_total",
        "amount_query": "SELECT COALESCE(SUM(payment_value), 0) FROM order_payments",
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
        "count_query": "SELECT COUNT(DISTINCT product_id) FROM order_items",
        "amount_column": "ingresos",
        "amount_query": "SELECT COALESCE(SUM(price), 0) FROM order_items",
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
        "count_query": "SELECT COUNT(DISTINCT seller_id) FROM order_items",
        "amount_column": "ingresos",
        "amount_query": "SELECT COALESCE(SUM(price), 0) FROM order_items",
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
        "count_query": "SELECT COUNT(*) FROM orders",
        "amount_column": "total_pagado",
        "amount_query": (
            "SELECT COALESCE(SUM(p.payment_value), 0) "
            "FROM order_payments AS p INNER JOIN orders AS o ON o.order_id = p.order_id"
        ),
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
    "vendedores_dashboard": {
        "query": "vendedores_dashboard.sql",
        "file": "vendedores_dashboard.csv",
        "grain": ["seller_id", "anio", "estado"],
        "count_query": (
            "SELECT COUNT(*) FROM ("
            "SELECT oi.seller_id, YEAR(o.order_purchase_timestamp) AS anio, "
            "c.customer_state AS estado "
            "FROM order_items AS oi "
            "INNER JOIN orders AS o ON o.order_id = oi.order_id "
            "INNER JOIN customers AS c ON c.customer_id = o.customer_id "
            "GROUP BY oi.seller_id, YEAR(o.order_purchase_timestamp), c.customer_state"
            ") AS recuento_vendedores"
        ),
        "amount_column": "ingresos",
        "amount_query": (
            "SELECT COALESCE(SUM(oi.price), 0) FROM order_items AS oi "
            "INNER JOIN orders AS o ON o.order_id = oi.order_id "
            "INNER JOIN customers AS c ON c.customer_id = o.customer_id"
        ),
        "columns": ["seller_id", "anio", "estado", "ingresos"],
    },
    "categorias_dashboard": {
        "query": "categorias_dashboard.sql",
        "file": "categorias_dashboard.csv",
        "grain": ["categoria", "anio", "estado"],
        "count_query": (
            "SELECT COUNT(*) FROM ("
            "SELECT COALESCE(ct.product_category_name_english, "
            "p.product_category_name, 'Sin categoría') AS categoria, "
            "YEAR(o.order_purchase_timestamp) AS anio, "
            "c.customer_state AS estado "
            "FROM order_items AS oi "
            "INNER JOIN orders AS o ON o.order_id = oi.order_id "
            "INNER JOIN customers AS c ON c.customer_id = o.customer_id "
            "LEFT JOIN products AS p ON p.product_id = oi.product_id "
            "LEFT JOIN categoria_traduccion AS ct "
            "ON ct.product_category_name = p.product_category_name "
            "GROUP BY COALESCE(ct.product_category_name_english, "
            "p.product_category_name, 'Sin categoría'), "
            "YEAR(o.order_purchase_timestamp), c.customer_state"
            ") AS recuento_categorias"
        ),
        "amount_column": "ingresos",
        "amount_query": (
            "SELECT COALESCE(SUM(oi.price), 0) FROM order_items AS oi "
            "INNER JOIN orders AS o ON o.order_id = oi.order_id "
            "INNER JOIN customers AS c ON c.customer_id = o.customer_id"
        ),
        "columns": ["categoria", "anio", "estado", "ingresos", "unidades_vendidas"],
    },
}


def load_query(name: str) -> str:
    """Lee el fichero SQL de un dataset desde queries/."""
    return (QUERIES_DIR / f"{name}.sql").read_text(encoding="utf-8")


def run_query(engine: Engine, name: str) -> pd.DataFrame:
    """Ejecuta la query SQL del dataset y devuelve el resultado como DataFrame."""
    query = load_query(name)
    return pd.read_sql(text(query), engine)


def validate_grain(name: str, df: pd.DataFrame, grain: str | list[str]) -> None:
    """Valida la clave del grano: existe, no es nula y no se repite."""
    validaciones.validar_clave(df, grain, name)


def fetch_scalar(engine: Engine, query: str) -> float:
    """Ejecuta una consulta que devuelve un único valor escalar."""
    with engine.connect() as connection:
        return connection.execute(text(query)).scalar_one()


def dataset_total(df: pd.DataFrame, dataset: str) -> float:
    """Suma la columna de facturación del dataset (0 si no hay filas)."""
    column = DATASETS[dataset]["amount_column"]
    if column not in df.columns:
        raise ValueError(
            f"[{dataset}] Falta la columna de facturación '{column}' "
            "en el resultado de la query."
        )
    return float(df[column].sum())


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


def run_etl(
    engine: Engine | None = None,
    output_dir: Path = OUTPUT_DIR,
    on_progress: ProgressCallback | None = None,
) -> list[dict]:
    """Ejecuta el flujo ETL completo: extrae, valida, transforma y exporta cada dataset.

    ``on_progress`` permite informar del avance (dataset, filas y fichero generado).
    """
    owns_engine = engine is None
    if engine is None:
        engine = config.get_engine()
    results: list[dict] = []
    total = len(DATASETS)
    try:
        for index, (name, spec) in enumerate(DATASETS.items(), start=1):
            if on_progress:
                on_progress(f"[{index}/{total}] {name}: extrayendo y validando...")
            df = run_query(engine, name)
            validate_grain(name, df, spec["grain"])
            validaciones.validar_recuento(
                name, len(df), fetch_scalar(engine, spec["count_query"])
            )
            validaciones.validar_facturacion(
                name,
                dataset_total(df, name),
                fetch_scalar(engine, spec["amount_query"]),
            )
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
            if on_progress:
                on_progress(
                    f"[{index}/{total}] {name}: {int(len(df))} filas -> {path.name}"
                )
    finally:
        if owns_engine:
            engine.dispose()
    return results
