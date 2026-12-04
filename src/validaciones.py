"""Validaciones reutilizables del grano y de la coherencia de los datasets.

Cada función lanza ``ValueError`` con un mensaje que identifica el dataset, la
validación rota y el detalle, para que el ETL se detenga con información útil.
"""

from __future__ import annotations

import pandas as pd

# Tolerancia acordada para reconciliar importes (BRL) en specs/01-grano-kpis.md.
TOLERANCIA_FACTURACION = 0.01


def _importe(valor: float | int | None) -> float:
    """Normaliza un importe agregado: nulos y vacíos cuentan como cero."""
    if valor is None or pd.isna(valor):
        return 0.0
    return float(valor)


def validar_clave(df: pd.DataFrame, clave: str, dataset: str) -> None:
    """Comprueba que la clave del grano existe, no tiene nulos y no se repite."""
    if clave not in df.columns:
        raise ValueError(
            f"[{dataset}] La clave del grano '{clave}' no está en el resultado de la query."
        )
    if bool(df[clave].isna().any()):
        raise ValueError(f"[{dataset}] La clave del grano '{clave}' tiene valores nulos.")
    duplicados = int(df[clave].duplicated().sum())
    if duplicados:
        raise ValueError(
            f"[{dataset}] La clave del grano '{clave}' tiene {duplicados} valores duplicados."
        )


def validar_recuento(dataset: str, filas: int, esperadas: int) -> None:
    """Comprueba que el dataset tiene exactamente las filas de la consulta de referencia."""
    if int(filas) != int(esperadas):
        raise ValueError(
            f"[{dataset}] Recuento inesperado: {int(filas)} filas, "
            f"se esperaban {int(esperadas)} según la consulta de referencia."
        )


def validar_facturacion(
    dataset: str,
    total: float | int | None,
    referencia: float | int | None,
    tolerancia: float = TOLERANCIA_FACTURACION,
) -> None:
    """Comprueba que la facturación del dataset cuadra con su tabla de origen."""
    obtenido = _importe(total)
    esperado = _importe(referencia)
    if abs(obtenido - esperado) > tolerancia:
        raise ValueError(
            f"[{dataset}] Facturación incoherente: el dataset suma {obtenido:.2f} "
            f"y el origen {esperado:.2f} (tolerancia {tolerancia:.2f})."
        )
