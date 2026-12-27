# Compras públicas de TI por tipo de entidad en 2025

Este informe conserva el primer corte de clasificación del 22 de diciembre de 2026 (commit `e52d014`). La clasificación ampliada y los resultados vigentes están en el [dashboard de demanda TI](dashboard_ti_2025.md). Las cifras por grupo de este informe corresponden a las 73 asignaciones iniciales.

El **sector municipal** registró más órdenes de TI, con **29.216, el 42,9 %** del total. Las **universidades estatales** registraron **7.301 órdenes y $18.444 millones netos**. Los **ministerios y subsecretarías identificados** registraron **2.671 órdenes y $36.792 millones netos**. Los portátiles lideran por frecuencia en universidades y el software de gestión de licencias en ministerios y subsecretarías.

## Qué se midió

Se analizaron **68.131 órdenes** de **1.116 organismos**, emitidas entre enero y diciembre de 2025, aceptadas o con recepción conforme. Se aplicó la regla de 43 clases TI más el producto Cable de redes. Hay **378 códigos de producto o servicio con actividad**, neto elegible en **62.413 órdenes** y comuna identificada en **54.199**. El neto total de las líneas TI elegibles es **$513.543 millones**.

Se cuenta cada orden una vez por selección. Puede aparecer en varios productos o rubros. El monto suma las líneas TI que cumplen el filtro bajo los criterios monetarios del proyecto, en pesos de 2025 antes de impuestos. El monto describe lo publicado en la orden de compra. La serie mensual usa la fecha de envío. La geografía corresponde a la unidad que emitió la orden. [Alcance y método del corte](demanda_ti_2025.md)

## Cuánto compró cada tipo

| Tipo de entidad o sector de referencia | Entidades activas | Órdenes | Con neto | Con comuna | Neto en millones de CLP |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sector municipal | 392 | 29.216 | 96,0 % | 88,3 % | $77.710 |
| Sector salud | 224 | 12.539 | 88,6 % | 72,4 % | $53.087 |
| Universidades estatales | 18 | 7.301 | 92,3 % | 71,1 % | $18.444 |
| Servicios y otros del Gobierno Central | 177 | 7.107 | 82,5 % | 78,9 % | $263.374 |
| Otros del directorio | 201 | 3.706 | 94,3 % | 78,7 % | $19.841 |
| Fuerzas Armadas y policías | 8 | 3.320 | 95,4 % | 72,7 % | $30.608 |
| Ministerios y subsecretarías | 38 | 2.671 | 74,8 % | 67,5 % | $36.792 |
| Sector obras públicas | 29 | 744 | 91,1 % | 61,6 % | $6.898 |
| Sector legislativo y judicial | 11 | 710 | 84,9 % | 51,8 % | $2.554 |
| Gobiernos regionales | 16 | 600 | 87,7 % | 88,2 % | $2.947 |
| Órganos autónomos de justicia | 1 | 141 | 92,2 % | 33,3 % | $1.148 |
| Sector ambiguo | 1 | 76 | 94,7 % | 0,0 % | $138 |
| **Total** | **1.116** | **68.131** | **91,6 %** | **79,6 %** | **$513.543** |

**La frecuencia y el monto cuentan historias distintas.** En las universidades, la orden elegible promedio fue de **$2,74 millones** y la mediana de **$0,66 millones**. En ministerios y subsecretarías fueron **$18,42 millones** y **$1,09 millones**, respectivamente. El 50 % central de las órdenes quedó entre $0,23 y $1,77 millones en universidades y entre $0,26 y $4,09 millones en ministerios y subsecretarías.

**Por qué los ministerios y subsecretarías suman más con menos órdenes.** El monto total es el número de órdenes con neto elegible multiplicado por su promedio. Los ministerios y subsecretarías tienen el **29,6 %** del número de órdenes elegibles de las universidades (1.997 frente a 6.740), pero su promedio es **6,73 veces** mayor. El producto de ambos factores da un monto de **1,99 veces** el universitario. La mediana ministerial es **1,66 veces** la universitaria. La brecha entre las dos razones refleja el peso de las órdenes grandes sobre el promedio.

Al aplicar el mismo umbral descriptivo de **$100 millones netos por orden** a ambos grupos, se identifican **55 órdenes ministeriales** por **$27.079 millones (73,6 % del neto ministerial)** y **16 universitarias** por **$6.554 millones (35,5 % del neto universitario)**. Por debajo de ese umbral, las universidades suman **$11.890 millones** y los ministerios **$9.714 millones**. El resultado principal conserva todas las órdenes elegibles. Visto por rubro, los ministerios suman **$23.654 millones en software**, frente a **$3.930 millones** en universidades, y las universidades registran más monto en hardware y redes. La comparación usa `resumen_tipo_ti` para órdenes elegibles, promedio y mediana, `demanda_ti` unida por organismo a `clasificacion_ti` para el umbral por orden y `detalle_tipo_ti` para el monto por rubro.

**Una sola orden domina el monto del Gobierno Central restante.** La orden de integración de sistemas del Registro Civil por **$192.623 millones** representa el **73,1 %** del monto del grupo y el **37,5 %** del total TI. El resultado principal la incluye. Si se retira solo esa orden como prueba de sensibilidad, el total baja a **$320.920 millones** y el grupo baja a cerca de **$70.751 millones**, por debajo del sector municipal. [Verificación de la orden de mayor monto](demanda_ti_2025.md#volumen-mensual)

## Qué compra cada tipo

| Tipo | Producto más frecuente | Órdenes del producto | Producto o servicio con mayor neto | Neto en millones de CLP |
| --- | --- | ---: | --- | ---: |
| Sector municipal | Impresoras multifunción | 3.344 | Servicio de internet | $7.120 |
| Sector salud | Impresoras multifunción | 1.551 | Software de gestión de licencias | $7.259 |
| Universidades estatales | Computadores portátiles | 1.252 | Servidores de acceso | $3.612 |
| Servicios y otros del Gobierno Central | Software de gestión de licencias | 1.068 | Integración de sistemas | $192.626 |
| Ministerios y subsecretarías | Software de gestión de licencias | 523 | Software de gestión de licencias | $7.224 |
| Fuerzas Armadas y policías | Impresoras multifunción | 436 | Software de gestión de licencias | $4.014 |
| Gobiernos regionales | Software de gestión de licencias | 104 | Impresoras multifunción | $454 |

En universidades, **las 18 entidades** compraron portátiles en el corte y el producto sumó **$2.514 millones**. En ministerios y subsecretarías, **36 de las 38 entidades activas** registraron software de gestión de licencias. Al agrupar por rubro, el hardware reúne **5.150 órdenes y $9.580 millones** en universidades. En ministerios y subsecretarías, hardware aparece en **1.266 órdenes** y software en **1.014**, mientras que software reúne **$23.650 millones** frente a **$5.130 millones** de hardware. Una orden que incluye ambos rubros aparece en ambos conteos.

## Cómo se movió el volumen mensual

La tabla muestra órdenes únicas. La vista mensual de reproducción incluye monto, entidades activas y cobertura monetaria para los doce meses de cada grupo.

| Mes | Municipal | Salud | Universidades | Ministerios y subsecretarías | Gobierno Central restante |
| --- | ---: | ---: | ---: | ---: | ---: |
| Enero | 1.732 | 1.300 | 590 | 155 | 312 |
| Febrero | 2.023 | 997 | 99 | 154 | 450 |
| Marzo | 2.380 | 1.130 | 524 | 193 | 540 |
| Abril | 2.624 | 1.135 | 710 | 164 | 531 |
| Mayo | 2.454 | 1.028 | 679 | 158 | 504 |
| Junio | 2.481 | 1.038 | 651 | 216 | 603 |
| Julio | 2.456 | 1.086 | 647 | 234 | 618 |
| Agosto | 2.421 | 1.033 | 604 | 220 | 626 |
| Septiembre | 2.302 | 839 | 535 | 206 | 587 |
| Octubre | 2.630 | 926 | 741 | 264 | 765 |
| Noviembre | 2.826 | 967 | 752 | 308 | 668 |
| Diciembre | 2.887 | 1.060 | 769 | 399 | 903 |

Diciembre lideró en órdenes para el sector municipal, las universidades y los ministerios y subsecretarías. En universidades, **febrero tuvo solo 99 órdenes**, pero fue su mayor mes por monto, con **$3.640 millones**. La mayor orden elegible de todo el año para ese tipo fue de aproximadamente **$3.513 millones**. En ministerios y subsecretarías, **agosto lideró por monto** con **$11.360 millones** y **220 órdenes**, frente a **399 órdenes y $2.270 millones** en diciembre. Estas diferencias describen 2025. Una estimación de estacionalidad requiere más años comparables.

## Dónde compran

| Tipo | Región con más órdenes | Órdenes en esa región | Comuna con más órdenes entre las identificadas | Órdenes en esa comuna |
| --- | --- | ---: | --- | ---: |
| Sector municipal | Metropolitana | 4.861 | Copiapó | 384 |
| Sector salud | Metropolitana | 3.379 | Providencia | 558 |
| Universidades estatales | Metropolitana | 3.614 | Estación Central | 818 |
| Ministerios y subsecretarías | Metropolitana | 1.967 | Santiago | 1.208 |
| Servicios y otros del Gobierno Central | Metropolitana | 4.251 | Santiago | 2.514 |
| Fuerzas Armadas y policías | Metropolitana | 1.464 | Valparaíso | 348 |
| Gobiernos regionales | Tarapacá | 105 | Iquique | 105 |

El sector municipal tiene una distribución más extendida. Su primera región concentra **el 16,6 %** de sus órdenes y Valparaíso y Biobío le siguen con 3.300 y 3.168. La Metropolitana concentra **el 73,6 %** de las órdenes ministeriales y **el 49,5 %** de las universitarias. La comuna de mayor frecuencia se calcula entre las identificadas y puede pertenecer a una región distinta de la que lidera en el total. Los conteos de órdenes sin comuna se conservan en el total de su región.

### Ejemplo de cruce y recorrido al detalle

Al seleccionar **portátiles `43211503` en Biobío**, el sector municipal registra **361 órdenes de 33 entidades activas y $541,49 millones**. Las universidades estatales registran **77 órdenes de una entidad y $121,85 millones**, todas con comuna identificada en Concepción. Salud registra **73 órdenes de 10 entidades y $127,44 millones**. En el cruce universitario, septiembre aporta **14 órdenes**, el mes de mayor frecuencia, y agosto **$30,87 millones**, el mayor monto. En el sector salud, la orden observada en febrero queda sin neto elegible. La vista muestra ese mes con actividad y monto vacío.

La interfaz actual permite abrir el tipo **Universidades estatales** con doble clic y seguir **tipo → organismo → unidad → orden → líneas de producto**. Conserva el código de producto, el período y los filtros territoriales al bajar y regresar. Al abrir una orden, el detalle indica qué productos aportan al neto filtrado y el código de orden permite consultar la fuente. Los cambios de nivel deben reconciliar con las órdenes y el monto de la selección anterior. El recorrido por consultas ya está disponible. La interacción está disponible en el dashboard local.

## Cómo se clasificaron los compradores

El estudio cruza el código de organismo con el directorio de ChileCompra, agrupando previamente sus sectores distintos. **73 organismos** tienen asignación explícita por código y referencia. Se verificaron las **18 universidades estatales**, se identificaron **38 organismos ministeriales o subsecretarías** y se separaron **16 gobiernos regionales**. El Ministerio Público figura entre los órganos autónomos de justicia. Los códigos de direcciones y reparticiones de Obras Públicas que permanecen en su sector de origen conservan esa etiqueta. [Universidades estatales en la admisión 2025](https://www.uestatales.cl/eligeuestatales-paso-a-paso-para-postular-con-tus-resultados-paes-en-el-proceso-de-admision-2025/) · [Ley de Presupuestos 2025](https://www.dipres.gob.cl/598/articles-363446_doc_pdf.pdf) · [Ejecución trimestral 2025 de DIPRES](https://www.dipres.gob.cl/597/articles-379832_doc_pdf.pdf#page=6) · [Gobiernos regionales en el anexo institucional de DIPRES](https://www.dipres.gob.cl/598/articles-406741_doc_pdf.pdf#page=79) · [Autonomía del Ministerio Público](https://www.fiscaliadechile.cl/index.php/victimas-y-testigos/adultos/que-hace-la-fiscalia)

Los otros **1.042 organismos** con sector único conservan su agrupación del directorio y uno queda ambiguo. Los sectores amplios son aproximaciones administrativas de una referencia descargada en diciembre de 2026. Por ejemplo, los **392 códigos del sector municipal** incluyen entidades del sector, además de municipios. El grupo de Gobierno Central restante mezcla servicios con otros organismos. La tabla de clasificación conserva el sector original, el tipo aplicado y su evidencia para revisar estos casos sin reclasificarlos por el nombre. [Correspondencia por código ampliada](../dbt/seeds/referencias/tipos_institucionales_2025.csv) · [Diagnóstico del directorio](especificacion_demanda_ti_2025.md#diagnóstico-del-directorio)

## Reproducir y abrir el detalle

Desde la raíz del repositorio, con la base reconstruida, el módulo imprime CSV del corte vigente en la terminal. La base se abre en modo de solo lectura y las consultas leen los modelos permanentes de dbt. Para reconstruir exactamente los grupos históricos de este informe se requieren los archivos del commit `e52d014` y la base del corte inicial.

```bash
.venv-dbt/bin/python -m chile_procurement.analysis.tipos_ti_2025
.venv-dbt/bin/python -m chile_procurement.analysis.tipos_ti_2025 \
  --vista mensual_tipo_ti --tipo 'Universidades estatales'
.venv-dbt/bin/python -m chile_procurement.analysis.tipos_ti_2025 \
  --vista detalle_tipo_ti --tipo 'Universidades estatales' \
  --producto 43211503 --region 08 --mes 12
```

También están disponibles `clasificacion_ti`, `productos_tipo_ti` y `territorial_tipo_ti`. En territorio, el campo `total_regional` permite elegir entre subtotales de región y registros comunales. El detalle admite filtros por código de organismo, unidad, orden, región, comuna y producto, así como por mes y rubro. Para reconstruir un cruce desde el detalle, contar órdenes y organismos distintos y sumar el neto de producto. La consulta conserva filas con neto vacío y distingue evidencia comunal. [Consultas de tipos institucionales](../dbt/analyses/dbeaver/11_tipos_institucionales_ti.sql)

Se verificó que las **78.851 combinaciones de orden y producto** sean únicas, que cada organismo tenga una sola clasificación y que los conteos y montos se conserven al incluir tipos, meses y territorio. La [especificación](especificacion_demanda_ti_2025.md) documenta los criterios para ampliar la evidencia institucional y la navegación.
