import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text
from sqlalchemy.engine import Engine

_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
_REQUIRED_VARIABLES = ("DB_HOST", "DB_PORT", "DB_USER", "DB_PASSWORD", "DB_NAME")

load_dotenv(_ENV_FILE)


@dataclass(frozen=True)
class DatabaseConfig:
    host: str
    port: int
    user: str
    password: str
    database: str


def get_database_config() -> DatabaseConfig:
    values = {name: os.getenv(name) for name in _REQUIRED_VARIABLES}
    missing = [
        name
        for name, value in values.items()
        if value is None or not value.strip()
    ]
    if missing:
        missing_names = ", ".join(missing)
        raise ValueError(f"Faltan variables de conexión en .env: {missing_names}")

    raw_port = values["DB_PORT"] or ""
    try:
        port = int(raw_port)
    except ValueError:
        raise ValueError("DB_PORT debe ser un número entero entre 1 y 65535") from None

    if not 1 <= port <= 65535:
        raise ValueError("DB_PORT debe ser un número entero entre 1 y 65535")

    return DatabaseConfig(
        host=values["DB_HOST"] or "",
        port=port,
        user=values["DB_USER"] or "",
        password=values["DB_PASSWORD"] or "",
        database=values["DB_NAME"] or "",
    )


def get_database_url() -> URL:
    """Construye la URL de conexión a partir de la configuración validada."""
    config = get_database_config()
    return URL.create(
        "mysql+mysqlconnector",
        username=config.user,
        password=config.password,
        host=config.host,
        port=config.port,
        database=config.database,
    )


def get_engine() -> Engine:
    """Crea el motor de SQLAlchemy (no abre conexión hasta que se usa)."""
    return create_engine(get_database_url(), pool_pre_ping=True)


def test_connection() -> None:
    """Comprueba que MySQL responde ejecutando un `SELECT 1`."""
    config = get_database_config()
    engine = get_engine()
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:
        raise ConnectionError(
            f"No se pudo conectar a MySQL en {config.host}:{config.port} "
            f"(base de datos '{config.database}'): {exc}"
        ) from exc
    finally:
        engine.dispose()


if __name__ == "__main__":
    test_connection()
    print("Conexión a MySQL correcta")
