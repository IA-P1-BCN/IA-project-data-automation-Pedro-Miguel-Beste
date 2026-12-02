import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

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
