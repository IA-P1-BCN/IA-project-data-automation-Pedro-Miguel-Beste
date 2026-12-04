# Pull Request

## Resumen del cambio

<!-- Explica brevemente qué se hizo y por qué. -->

## Tipo de cambio

<!-- Las casillas de esta sección se marcan automáticamente según los archivos modificados. -->

- [ ] Documentación / Grano / KPIs (`README.md`)
- [ ] Consultas SQL (`queries/`)
- [ ] Pipeline ETL (`src/`, `main.py`)
- [ ] Dashboard (`dashboard/app.py`)
- [ ] Otro: <!-- describe -->

## Comprobaciones automáticas de CI

<!-- No editar a mano: las marca .github/workflows/ci.yml -->

- [ ] Lint (`ruff check .`)
- [ ] Sintaxis Python (`python -m compileall`)

## Juego de pruebas / Validaciones realizadas

- [ ] Respeto del grano acordado (sin duplicados en la clave principal del dataset/CSV).
- [ ] Sin inflación de cifras (ej. facturación o pedidos coherentes tras JOINs).
- [ ] Sin nulos inesperados ni errores de formato o tipos en columnas clave.
- [ ] Ejecución de `python main.py` sin errores y revisión de los CSV en `output/` (si aplica).
- [ ] Ejecución de `streamlit run dashboard/app.py` comprobando filtros, KPIs y gráficos (si aplica).

## Evidencia rápida

<!-- Pega conteo de filas, salida de validación o describe la prueba realizada. -->
