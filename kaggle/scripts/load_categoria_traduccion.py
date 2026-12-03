from pathlib import Path

import pandas as pd
from src.config import get_database_config
from sqlalchemy import URL, create_engine

project_root = Path(__file__).resolve().parents[2]
config = get_database_config()

csv_path = project_root / "kaggle" / "data" / "product_category_name_translation.csv"
df = pd.read_csv(csv_path)

date_columns = [
    column
    for column in df.columns
    if column.endswith(("_date", "_timestamp", "_at"))
]
for column in date_columns:
    df[column] = pd.to_datetime(df[column], errors="coerce")

url = URL.create(
    "mysql+mysqlconnector",
    username=config.user,
    password=config.password,
    host=config.host,
    port=config.port,
    database=config.database,
)
engine = create_engine(url)

df.to_sql(
    "categoria_traduccion",
    engine,
    if_exists="fail",
    index=False,
    chunksize=10_000,
)
engine.dispose()

print(f"Filas cargadas: {len(df)}")
