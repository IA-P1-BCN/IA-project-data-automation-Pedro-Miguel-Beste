"""Tests del punto de entrada: progreso, resumen y códigos de salida."""

import main


def test_run_muestra_progreso_y_resumen(monkeypatch, capsys):
    def fake_run_etl(on_progress=None):
        assert on_progress is not None
        on_progress("[1/2] clientes_actividad: extrayendo y validando...")
        return [
            {"dataset": "clientes_actividad", "file": "clientes_actividad.csv", "rows": 3},
            {"dataset": "vendedores", "file": "vendedores.csv", "rows": 2},
        ]

    monkeypatch.setattr(main.olist_ETL, "run_etl", fake_run_etl)

    assert main.run() == 0
    salida = capsys.readouterr().out
    assert "iniciando ejecución" in salida
    assert "[1/2] clientes_actividad" in salida
    assert "2 datasets, 5 filas en total" in salida


def test_run_devuelve_1_y_escribe_el_error_en_stderr(monkeypatch, capsys):
    def fake_run_etl(on_progress=None):
        raise ValueError("[entregas_retrasos] Recuento inesperado: 10 filas.")

    monkeypatch.setattr(main.olist_ETL, "run_etl", fake_run_etl)

    assert main.run() == 1
    capturado = capsys.readouterr()
    assert "Error en el ETL" in capturado.err
    assert "Recuento inesperado" in capturado.err
    assert "ETL completado" not in capturado.out
