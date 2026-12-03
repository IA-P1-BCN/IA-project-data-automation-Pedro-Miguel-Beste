from pathlib import Path

import pandas as pd
import streamlit as st

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "output"
CUSTOMERS = "clientes_actividad"
ORDERS = "entregas_retrasos"
DATASETS = {
    CUSTOMERS: (
        {"customer_unique_id": "string", "estado": "string", "ciudad": "string"},
        ("primera_compra", "ultima_compra"),
    ),
    "catalogo_productos": ({"product_id": "string", "categoria": "string"}, ()),
    "vendedores": ({"seller_id": "string", "estado": "string", "ciudad": "string"}, ()),
    ORDERS: (
        {
            "order_id": "string",
            "estado": "string",
            "order_status": "string",
            "total_pagado": "float64",
            "dias_entrega": "Int64",
            "dias_retraso": "Int64",
            "con_retraso": "Int64",
        },
        ("fecha_compra", "fecha_entrega", "fecha_estimada"),
    ),
}


@st.cache_data(show_spinner=False)
def load_csv(path: Path, modified_ns: int, size: int) -> pd.DataFrame:
    dtypes, dates = DATASETS[path.stem]
    frame = pd.read_csv(path, dtype=dtypes, keep_default_na=False, na_values=[""])
    for column in dates:
        frame[column] = pd.to_datetime(frame[column], format="%Y-%m-%d").astype("datetime64[ns]")
    if path.stem == ORDERS:
        frame["con_retraso"] = frame["con_retraso"].astype("boolean")
    return frame


def main() -> None:
    st.set_page_config(page_title="Olist", layout="wide")
    st.title("Olist")
    paths = [OUTPUT_DIR / f"{name}.csv" for name in DATASETS]
    try:
        missing = [path.name for path in paths if not path.is_file()]
        if missing:
            st.warning(f"Faltan los CSV: {', '.join(missing)}. Ejecuta `python main.py` para generarlos.")
            return
        data = {}
        for path in paths:
            metadata = path.stat()
            data[path.stem] = load_csv(path, metadata.st_mtime_ns, metadata.st_size)
    except FileNotFoundError:
        st.warning("Faltan archivos CSV. Ejecuta `python main.py` para generarlos.")
        return
    except (OSError, KeyError, ValueError) as error:
        st.error(f"No se pudieron cargar los CSV: {error}")
        return


if __name__ == "__main__":
    main()
