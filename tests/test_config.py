import pytest
from sqlalchemy.engine import URL

from src import config


def _set_env(monkeypatch, **overrides):
    values = {
        "DB_HOST": "localhost",
        "DB_PORT": "3306",
        "DB_USER": "user",
        "DB_PASSWORD": "secret",
        "DB_NAME": "olist",
    }
    values.update(overrides)
    for name, value in values.items():
        monkeypatch.setenv(name, value)


def test_get_database_config_reads_env(monkeypatch):
    _set_env(monkeypatch)
    result = config.get_database_config()
    assert result.host == "localhost"
    assert result.port == 3306
    assert result.database == "olist"


def test_get_database_config_reports_missing_variable(monkeypatch):
    _set_env(monkeypatch, DB_PASSWORD="")
    with pytest.raises(ValueError, match="DB_PASSWORD"):
        config.get_database_config()


def test_get_database_config_rejects_invalid_port(monkeypatch):
    _set_env(monkeypatch, DB_PORT="no-es-un-puerto")
    with pytest.raises(ValueError, match="DB_PORT"):
        config.get_database_config()


def test_get_database_url_uses_expected_driver(monkeypatch):
    _set_env(monkeypatch)
    url = config.get_database_url()
    assert isinstance(url, URL)
    assert url.drivername == "mysql+mysqlconnector"
    assert url.host == "localhost"
    assert url.port == 3306
    assert url.database == "olist"
    assert url.password == "secret"


class _FakeConnection:
    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return False

    def execute(self, statement):
        self.statement = statement


class _FakeEngine:
    def __init__(self, *, fail=False):
        self.fail = fail
        self.disposed = False

    def connect(self):
        if self.fail:
            raise RuntimeError("fallo simulado")
        return _FakeConnection()

    def dispose(self):
        self.disposed = True


def test_test_connection_disposes_engine(monkeypatch):
    _set_env(monkeypatch)
    engine = _FakeEngine()
    monkeypatch.setattr(config, "get_engine", lambda: engine)
    config.test_connection()
    assert engine.disposed


def test_test_connection_error_is_clear_and_hides_password(monkeypatch):
    _set_env(monkeypatch)
    engine = _FakeEngine(fail=True)
    monkeypatch.setattr(config, "get_engine", lambda: engine)
    with pytest.raises(ConnectionError) as excinfo:
        config.test_connection()
    message = str(excinfo.value)
    assert "localhost:3306" in message
    assert "olist" in message
    assert "secret" not in message
    assert engine.disposed
