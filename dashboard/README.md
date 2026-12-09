# Dashboard de Olist

El dashboard de Streamlit lee los cuatro CSV de negocio y los dos agregados auxiliares
de `output/`, y reutiliza los datos en caché mientras los archivos no cambien.

Muestra los cuatro KPIs principales, la distribución de pedidos por cliente, la
facturación por estado, la evolución mensual de pedidos y entregas, los rankings
de vendedores y categorías por ingresos, y una tabla seleccionable, ordenable y
descargable. Los filtros de año y estado se aplican a los gráficos y a las tablas
que contienen esas dimensiones. El año selecciona pedidos por fecha de compra; el
estado representa el del cliente.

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

## Guía de uso

Flujo típico para analizar el negocio con este dashboard:

1. **Generar los CSV:** desde la raíz del repositorio, ejecutar `python main.py`. Requiere la
   base de datos MySQL operativa y las credenciales en `.env`.
2. **Arrancar el dashboard:** `streamlit run dashboard/app.py` y abrir la dirección que indique
   Streamlit (normalmente `http://localhost:8501`).
3. **Explorar los KPIs y gráficos:** los cuatro KPIs se muestran arriba; los cuatro gráficos cubren
   los ejes de clientes, geografía, tiempo y vendedores/categorías.
4. **Aplicar filtros:** usar la barra lateral (año y estado). El año filtra por fecha de compra y
   el estado por el cliente; los rankings usan los agregados por año y estado.
5. **Interpretar:** el gráfico temporal distingue pedidos (por compra) de entregas (por entrega);
   los rankings suman ingresos por artículo sin flete.

Si faltan CSV, el dashboard permite generarlos con el botón **Re-ejecutar ETL** de la
barra lateral (o ejecutando `python main.py`).

## Re-ejecutar el ETL

La barra lateral incluye el botón **Re-ejecutar ETL**. Al pulsarlo, el dashboard lanza
`python main.py` en un subproceso y, si termina correctamente, limpia la caché de
Streamlit y recarga los CSV automáticamente. Requiere la base de datos MySQL operativa y
las credenciales de `.env`. Si el ETL falla, se muestran el código de salida y la salida
del proceso para diagnosticarlo.

## Mapa de facturación

El mapa de Brasil aplica los filtros de año y estado y usa los mismos importes
que el gráfico de barras. Al pasar el cursor sobre un estado coloreado aparecen
su nombre y la facturación en reales. En gris se muestran los estados sin
datos para la selección. El contorno de Brasil permanece visible al filtrar
por un estado.

Los límites se incluyen en `dashboard/data/brasil-uf.geojson` y proceden de la
[API de malhas del IBGE](https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?formato=application%2Fvnd.geo%2Bjson&qualidade=minima&intrarregiao=UF).
Los nombres y siglas se obtuvieron de la
[API de localidades del IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/estados).
El contorno nacional se incluye en `dashboard/data/brasil-contorno.geojson` y
procede de la [misma API del IBGE, sin divisiones internas](https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?formato=application%2Fvnd.geo%2Bjson&qualidade=minima).

## Tabla de datos

En la sección **Tabla de datos**, selecciona uno de los seis CSV. Haz clic en una
cabecera para ordenar la tabla y usa **Descargar tabla en CSV** para exportar las
filas mostradas con las columnas del contrato.

Pedidos y agregados auxiliares respetan los filtros globales; clientes se filtra
por su última compra. Productos y vendedores muestran el histórico completo porque
sus CSV no contienen año ni estado del cliente; la aplicación lo indica en pantalla.

## Datos necesarios

El dashboard espera `clientes_actividad.csv`, `catalogo_productos.csv`,
`vendedores.csv`, `entregas_retrasos.csv`, `vendedores_dashboard.csv` y
`categorias_dashboard.csv` en `output/`. Los dos últimos son agregados por año y
estado del cliente para que los rankings respondan a los filtros. Si falta alguno, la
aplicación indica qué archivos faltan y muestra el comando `python main.py` para
generarlos. Para ejecutar ese comando necesitas el ETL operativo y la conexión
a MySQL configurada según el [README del proyecto](../README.md).

Consulta el [contrato CSV](../specs/08-contrato-csv.md) para ver las columnas y
los tipos que espera la aplicación.
