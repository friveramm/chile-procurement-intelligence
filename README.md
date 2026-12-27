# chile-procurement-intelligence
End-to-end data analytics and business intelligence platform for Chile's public procurement market, focused on market opportunities, competitive analysis, and data-driven strategic decisions.

## Comprensión del negocio y descubrimiento de datos

- [Problema de negocio y preguntas](docs/business_understanding.md)
- [Alcance del estudio TI y consulta reproducible](docs/business_understanding.md#alcance-del-estudio-ti)
- [Compradores y demanda de TI institucional en 2025](docs/demanda_ti_2025.md)
- [Especificación del estudio de demanda TI 2025](docs/especificacion_demanda_ti_2025.md)
- [Análisis inicial de compras TI por tipo de entidad en 2025](docs/demanda_ti_por_tipo_2025.md)
- [Dashboard interactivo de demanda TI 2025](docs/dashboard_ti_2025.md)
- [Inventario y verificación de fuentes](docs/data_sources.md)
- [Hoja de ruta del MVP](docs/roadmap.md)
- [Propuesta de arquitectura analítica integrada](docs/arquitectura_analitica.md)

## Análisis exploratorio de órdenes de compra

El [EDA de 2025](docs/eda_ordenes_de_compra_2025.md) describe el volumen de órdenes, el monto utilizable, los productos y servicios frecuentes, los proveedores, los organismos compradores y la actividad mensual. El análisis usa los Parquet locales y las listas de órdenes erróneas y diferencias de moneda guardadas en `data/raw/chilecompra/referencias/2026-12-12/`. El informe identifica las versiones de las particiones y los hashes de las dos listas. Para reproducir las mismas cifras se necesitan esas versiones, ya que ChileCompra puede actualizar los archivos.

```bash
.venv/bin/python -m chile_procurement.analysis.eda_ordenes_de_compra_2025
```

## Segmentación de mercado · piloto 2025

El [informe comparativo](docs/piloto_segmentacion_2025.md) analiza suministros para impresora, fax y fotocopiadora y servicios de comedor y banquetes. El [método y guía de reproducción](docs/metodo_segmentacion_2025.md) detalla los archivos de entrada, las 14 tablas Parquet locales, los controles y las figuras. Véase también el [diagnóstico previo](docs/segmentacion_de_mercado.md).

Con los datos y las tres referencias del corte indicado en la guía:

~~~bash
.venv/bin/python -m unittest tests.segmentacion.test_metricas
.venv/bin/python -m chile_procurement.analysis.segmentacion
.venv/bin/python -m chile_procurement.analysis.segmentacion.verificar
.venv/bin/python -m chile_procurement.analysis.segmentacion.figuras
~~~

## Accesibilidad comercial · piloto anual de Compra Ágil

El [informe ejecutivo de 2025](docs/piloto_accesibilidad_2025.md) compara la participación por solicitud, el comportamiento de proveedores, los compradores y el seguimiento a OC en tóner y catering. La [guía de reproducción y modelo de datos](docs/metodo_accesibilidad_2025.md) detalla las versiones, tablas, controles y limitaciones.

Con el entorno activo y las OC y referencias del proyecto, desde la raíz:

~~~bash
.venv/bin/python main.py --cotizaciones-2025
.venv/bin/python -m chile_procurement.analysis.accesibilidad
.venv/bin/python -m chile_procurement.analysis.accesibilidad.figuras
.venv/bin/python -m unittest tests.accesibilidad.test_piloto tests.segmentacion.test_metricas
.venv/bin/python -m chile_procurement.analysis.accesibilidad.verificar
~~~

A diferencia del flujo de OC y licitaciones, este corte conserva los ZIP de cotizaciones junto con los Parquet. Se reutilizan los originales locales y se requiere aproximadamente 1,85 GB para el conjunto completo de cotizaciones y sus resultados. Todo el contenido de `data/`, incluida la clave de seudonimización, debe permanecer privado.

### Diagnóstico inicial de Compra Ágil

El [diagnóstico de mayo de 2025](docs/accesibilidad_comercial.md) contrasta las solicitudes con respuestas de tóner y catering con las OC de mayo y junio. Incluye fuentes, controles, requisitos de reproducción y matriz de indicadores. Con las muestras locales indicadas, sin ticket ni acceso a red:

~~~bash
.venv/bin/python -m chile_procurement.analysis.diagnostico_accesibilidad
~~~

## Capa analítica · DuckDB y dbt Core

La [capa analítica](docs/capa_analitica.md) integra en una base DuckDB local las OC de 2025 de todas las clases y productos, el catálogo ONU y los resultados de Commercial Accessibility. Los modelos dbt de [dbt/](dbt/) se organizan en staging, intermediate, core (modelo dimensional), marts y auditoría. La base se consulta desde DBeaver en solo lectura. Véanse el [diccionario de datos y linaje](docs/diccionario_datos.md), el [informe de validación y rendimiento](docs/informe_validacion.md), los [umbrales de publicación](docs/umbrales_publicacion.md) y las [consultas de ejemplo](dbt/analyses/dbeaver/). El entorno `.venv-dbt` está aislado de `.venv`:

~~~bash
/usr/bin/python3.14 -m venv .venv-dbt
.venv-dbt/bin/pip install -r dbt/requirements.txt -e ".[warehouse]"
.venv-dbt/bin/python -m chile_procurement.warehouse.construir          # dbt build y publicación atómica
.venv-dbt/bin/python -m chile_procurement.warehouse.verificar
.venv-dbt/bin/python -m chile_procurement.warehouse.verificar_filtros
.venv-dbt/bin/python -m unittest tests.warehouse.test_funciones
~~~

## Ingesta de ChileCompra

La sección **Descarga masiva por URL** del [portal de datos abiertos de ChileCompra](https://datos-abiertos.chilecompra.cl/descargas) publica ZIP mensuales de órdenes de compra y licitaciones. La ingesta usa los patrones públicos `https://transparenciachc.blob.core.windows.net/oc-da/{año}-{mes}.zip` y `https://transparenciachc.blob.core.windows.net/lic-da/{año}-{mes}.zip`, con el mes sin cero inicial. El portal y las URL corresponden al mismo publicador. Cualquier cruce con otros reportes del portal debe verificar el solapamiento antes de agregar registros.

Desde la raíz del proyecto, con Python 3.14 y conexión a internet:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt  # instala el paquete de src/ en modo editable
.venv/bin/python main.py
```

El comando abarca desde enero de 2025 hasta el mes actual en Chile. Para acotar el rango y el espacio temporal, se pueden elegir los meses y procesar un ZIP por vez:

```bash
.venv/bin/python main.py --desde 2025-01 --hasta 2025-02 --trabajadores 1
```

Los datos se guardan como Parquet con compresión Zstandard en `data/raw/chilecompra/ordenes_de_compra/AAAA-MM.parquet` y `data/raw/chilecompra/licitaciones/AAAA-MM.parquet`. Los ZIP son temporales y el CSV se lee directamente del archivo comprimido. Se conservan las columnas y los valores como texto, incluidas las cadenas vacías, para evitar reinterpretar identificadores, fechas o importes durante la ingesta. Se prueba UTF-8, Windows-1252 y finalmente ISO-8859-1. La codificación elegida, la URL, el ETag, la fecha de modificación y el SHA-256 del ZIP quedan en los metadatos del Parquet.

Las filas con un número de columnas distinto al de la cabecera se guardan como texto en Parquet en `data/raw/chilecompra/filas_con_errores/`. El comando indica cuántas encontró. El hash del ZIP permite relacionar cada archivo de errores con su versión de origen.

La salida informa filas y tamaños por mes, meses sin publicar y errores. Al repetir el comando se reutilizan las versiones locales vigentes según el ETag y se actualizan las que cambiaron. El mes actual puede estar incompleto y las publicaciones históricas pueden recibir correcciones. La disponibilidad de un archivo acredita la cobertura de la descarga, no la completitud de sus registros ni la validez de las cifras para análisis.

### Criterio para construir indicadores

[ChileCompra](https://datos-abiertos.chilecompra.cl/descargas) advierte que las descargas masivas incluyen órdenes de compra en distintos estados y registros excluidos de sus estadísticas por errores en montos o moneda. La capa cruda conserva los estados y las órdenes publicadas. Cada indicador debe documentar los estados que incluye, el tratamiento de montos y monedas y las exclusiones que aplica. Para comparar con cifras oficiales, hay que consultar el listado de órdenes excluidas en **Datos Complementarios** y documentar las diferencias metodológicas.
