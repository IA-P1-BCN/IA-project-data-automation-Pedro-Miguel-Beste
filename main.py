"""Punto de entrada del pipeline: ejecuta el ETL y gestiona errores."""

import sys

from src import olist_ETL


def run() -> int:
    """Ejecuta el ETL completo y devuelve el código de salida."""
    print("ETL de Olist: iniciando ejecución")
    try:
        results = olist_ETL.run_etl(on_progress=print)
    except Exception as exc:
        print(f"Error en el ETL: {exc}", file=sys.stderr)
        return 1
    total = sum(int(result["rows"]) for result in results)
    print(f"ETL completado: {len(results)} datasets, {total} filas en total")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
