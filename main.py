"""Punto de entrada del pipeline: ejecuta el ETL y gestiona errores."""

from src import olist_ETL


def run() -> int:
    """Ejecuta el ETL completo y devuelve el código de salida."""
    try:
        results = olist_ETL.run_etl()
    except Exception as exc:
        print(f"Error en el ETL: {exc}")
        return 1
    for result in results:
        print(f"{result['dataset']}: {result['rows']} filas -> {result['file']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
