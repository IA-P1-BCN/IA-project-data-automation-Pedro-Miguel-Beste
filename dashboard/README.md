# Dashboard de Olist

El dashboard de Streamlit lee los cuatro CSV de `output/` y reutiliza los datos en
caché mientras los archivos no cambien.

## Instalación y arranque

Desde la raíz del repositorio, crea un entorno con Python 3.12 e instala las dependencias.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

En PowerShell, activa el entorno con `.venv\Scripts\Activate.ps1`.

Arranca el dashboard desde la raíz del repositorio.

```bash
streamlit run dashboard/app.py
```

Abre la dirección que indique Streamlit, normalmente `http://localhost:8501`.

## Datos necesarios

El dashboard espera `clientes_actividad.csv`, `catalogo_productos.csv`,
`vendedores.csv` y `entregas_retrasos.csv` en `output/`. Si falta alguno, la
aplicación indica qué archivos faltan y muestra el comando `python main.py` para
generarlos. Para ejecutar ese comando necesitas el ETL operativo y la conexión
a MySQL configurada según el [README del proyecto](../README.md).

Consulta el [contrato CSV](../specs/08-contrato-csv.md) para ver las columnas y
los tipos que espera la aplicación.
