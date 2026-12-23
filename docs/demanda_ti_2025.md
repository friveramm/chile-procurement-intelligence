# Compradores y demanda de TI institucional en 2025

En el [alcance TI del estudio](business_understanding.md#alcance-del-estudio-ti), **1.116 organismos** emitieron **68.131 órdenes distintas**, distribuidas en las 16 regiones. La Universidad de Chile lideró por frecuencia. El Servicio de Registro Civil e Identificación lideró por monto, debido principalmente a una orden de junio.

Este corte inicial aporta cifras de referencia y detalle para validación. La [especificación del estudio](especificacion_demanda_ti_2025.md) define la comparación principal por tipo de entidad pública, con desgloses por producto, mes y territorio.

## Quiénes compran más

| Organismo | Órdenes | Meses activos | Región con más órdenes | Comuna más frecuente entre las identificadas |
| --- | ---: | ---: | --- | --- |
| Universidad de Chile | 2.435 | 12 | Metropolitana · 2.433 | Santiago · 489 |
| Dirección de Abastecimiento de la Armada | 1.174 | 12 | Valparaíso · 699 | Valparaíso · 311 |
| División Logística del Ejército | 996 | 12 | Metropolitana · 575 | La Reina · 174 |
| Universidad de Santiago de Chile | 826 | 12 | Metropolitana · 826 | Estación Central · 818 |
| Servicio de Salud del Reloncaví | 560 | 12 | Los Lagos · 560 | Puerto Montt · 254 |

La región y la comuna corresponden a las unidades compradoras. Un organismo puede operar en varias ubicaciones. Por ejemplo, la Armada registró 699 órdenes en Valparaíso y 174 en Biobío.

El ranking cambia al ordenar por **neto TI observado**. Las cifras están en miles de millones de pesos chilenos nominales.

| Organismo | Neto TI (miles de millones de CLP) | Órdenes de actividad |
| --- | ---: | ---: |
| Servicio de Registro Civil e Identificación | 193,50 | 66 |
| Policía de Investigaciones de Chile | 11,19 | 218 |
| Dirección de Logística de Carabineros | 9,80 | 509 |
| Dirección General de Gendarmería de Chile | 7,22 | 468 |
| Subsecretaría del Trabajo | 6,93 | 35 |

Para prospectar, conviene consultar el comprador por categoría. En la clase **software de seguridad y protección** (`43233200`), por ejemplo, la Universidad de Chile registró 16 órdenes en 9 meses, la Subsecretaría de Salud Pública 14 en 7 meses y el Hospital Clínico Metropolitano de La Florida 11 en 9 meses.

## Productos con más compras

| Producto del catálogo | Órdenes distintas | Órdenes con neto | Neto TI observado (CLP, al peso) |
| --- | ---: | ---: | ---: |
| Impresoras multifunción (`43212110`) | 7.436 | 6.859 | $19.137.318.410 |
| Software de gestión de licencias (`43231512`) | 6.874 | 5.945 | $41.442.320.181 |
| Computadores portátiles (`43211503`) | 5.907 | 5.701 | $16.961.182.557 |

Las impresoras multifunción lideran por frecuencia, con compras de 813 organismos. Las 7.436 órdenes indican en cuántas compras aparece el código del producto. Una orden puede incluir varias unidades u otros productos. Los $19.137 millones son el neto observado de las líneas de ese producto en las 6.859 órdenes elegibles.

Por monto, lidera **Integración de sistemas** (`81111503`), con **$193.958.842.361 netos** en 53 de sus 75 órdenes. La orden del Registro Civil de junio explica el 99,3 % de ese monto. El ranking completo por código permite ordenar tanto por órdenes como por neto TI.

## Dónde se concentra la actividad

| Región | Órdenes |
| --- | ---: |
| Metropolitana de Santiago | 21.850 |
| Valparaíso | 6.715 |
| Biobío | 5.889 |
| Maule | 5.059 |
| Los Lagos | 4.477 |

La Región Metropolitana concentra el **32,1 %** de las órdenes. Entre las órdenes con comuna identificada, las mayores frecuencias corresponden a **Santiago** (5.561), **Valparaíso** (1.870), **Concepción** (1.216), **Providencia** (1.186) y **Talca** (1.111).

Hay comuna identificada para **54.199 órdenes (79,6 %)**. En 5.533 proviene de una licitación vinculada y en 48.666 la ciudad publicada coincide con la comuna declarada por la misma unidad en una licitación del año. Las otras 13.932 quedan sin comuna verificada. Cuando existe una ciudad publicada utilizable, se conserva en un campo separado. La cobertura comunal varía por comprador y mecanismo, por lo que el ranking comunal describe solo las órdenes con evidencia suficiente.

## Volumen mensual

![Órdenes únicas y neto TI mensual de 2025. Diciembre tiene más órdenes, mientras que junio concentra el mayor neto.](figuras/demanda_ti_2025.svg)

| Mes | Órdenes | Neto TI (miles de millones de CLP) |
| --- | ---: | ---: |
| Enero | 4.576 | 25,72 |
| Febrero | 4.269 | 27,04 |
| Marzo | 5.521 | 20,80 |
| Abril | 5.995 | 18,91 |
| Mayo | 5.573 | 23,43 |
| Junio | 5.743 | 215,92 |
| Julio | 5.855 | 27,41 |
| Agosto | 5.688 | 33,68 |
| Septiembre | 5.177 | 25,60 |
| Octubre | 6.167 | 26,79 |
| Noviembre | 6.427 | 28,34 |
| Diciembre | 7.140 | 39,90 |
| **Total** | **68.131** | **513,54** |

La orden `1186229-166-SE25`, del 24 de junio, aportó **192,62 mil millones de CLP** al rubro de servicios TI. Representa el **89,2 %** del neto de junio y el **37,5 %** del neto anual observado. El dato es el valor neto de la línea publicada. La serie muestra el mes de emisión de la orden y no un calendario de pagos, entregas o ejecución presupuestaria. Un solo año permite describir diferencias mensuales, con evidencia insuficiente para establecer estacionalidad.

## Método y reproducción

- **Población.** Órdenes enviadas en 2025, aceptadas o con recepción conforme, con al menos una línea en las 43 clases TI o en el producto de excepción `26121609`. Los conteos nacionales y geográficos deduplican por código de orden. Una orden con varias categorías puede aparecer en cada una de ellas. En Convenio Marco, las líneas sin clasificación quedan fuera del filtro y reducen la cobertura. [Regla de inclusión](business_understanding.md#alcance-del-estudio-ti)
- **Monto.** Se suma el neto de las líneas incluidas en 62.413 órdenes monetariamente elegibles. Se usa la regla de la capa analítica para moneda CLP, conciliación de la orden completa hasta 1 CLP y exclusión de órdenes con negativos u otros motivos definidos. [Capa analítica](capa_analitica.md)
- **Ubicación.** La región es la informada en cada orden y normalizada en DuckDB. La comuna se toma de licitaciones de las descargas locales de 2025. Se valida, en ese orden, el código de licitación junto con el organismo, unidad y región, o la concordancia de la ciudad con el nombre de la comuna para el mismo organismo, unidad y región. El segundo método corrobora el nombre mediante otra transacción. Ambos usan código CUT y coincidencias exactas tras normalizar espacios, mayúsculas y tildes. La comuna identifica a la unidad compradora y no indica el destino de entrega. [Planilla de SUBDERE](https://geoportal.cl/index.php/geoportal/catalog/35342/Planilla%20C%C3%B3digos%20%C3%9Anicos%20Territoriales%20%28CUT%29)
- **Referencia territorial.** [El CSV local](../dbt/analyses/referencias/comunas_cut.csv) conserva las columnas «Código Región», «Código Comuna 2018» y «Nombre Comuna» de la planilla `CUT_2018_v04.xls`, con códigos como texto. La planilla de origen tiene SHA-256 `d1b7fc3abb93cea3d115861579297d8bbdc9a7c762c958e646cd01b804df1ea0`.

Desde la raíz del repositorio, con la [base de 2025 construida](capa_analitica.md) y las particiones locales de órdenes y licitaciones, ejecuta:

```bash
.venv-dbt/bin/python -m chile_procurement.analysis.demanda_ti_2025
```

El comando lee DuckDB en modo de solo lectura y genera siete tablas Parquet en `data/processed/demanda_ti/2025/` y la figura mensual. Para explorar en DBeaver, ejecuta [09 · Alcance TI](../dbt/analyses/dbeaver/09_alcance_ti.sql) y [10 · Demanda TI](../dbt/analyses/dbeaver/10_demanda_ti.sql) en la misma conexión, con rutas relativas a la raíz del repositorio. Las tablas de compradores incluyen meses activos y última compra. El detalle incluye el código de orden para rastrear la fuente. La tabla mensual de compradores permite filtrar por organismo, región y comuna. El archivo `productos_ti.parquet` contiene el ranking por código de producto.
