# Método y reproducción · Compra Ágil 2025

[Informe comercial](piloto_accesibilidad_2025.md) · [Diagnóstico de fuentes y API](accesibilidad_comercial.md) · [Método monetario](metodo_segmentacion_2025.md)

## Ejecución

Desde la raíz, con el entorno del [README](../README.md), Python 3.14 y PyArrow 24.0.0. Se requieren los Parquet de OC de enero de 2025 a noviembre de 2026 y las dos listas de exclusión de la segmentación. El piloto no usa el ticket ni requiere instalaciones adicionales.

~~~bash
.venv/bin/python main.py --cotizaciones-2025
.venv/bin/python -m chile_procurement.analysis.accesibilidad
.venv/bin/python -m chile_procurement.analysis.accesibilidad.figuras
.venv/bin/python -m unittest tests.accesibilidad.test_piloto tests.segmentacion.test_metricas
.venv/bin/python -m chile_procurement.analysis.accesibilidad.verificar
~~~

La primera instrucción obtiene únicamente los archivos faltantes del corte y comprueba los existentes. Las restantes funcionan localmente. El contraste independiente vuelve a leer todos los CSV desde los ZIP y tarda más que el cálculo habitual. Debe terminar con «Verificación independiente correcta». Para inspeccionar resultados agregados sin revelar datos de proveedores:

~~~python
import pyarrow.parquet as pq

tabla = pq.read_table("data/processed/accesibilidad/2025/anual.parquet",
                      filters=[("poblacion", "=", "unico")])
print(tabla.select(["producto", "n", "p50", "fraccion_uno", "hhi_participacion"]))
~~~

## Ingesta y trazabilidad

- [Ingesta](../src/chile_procurement/ingestion/cotizaciones.py) con cabeceras y dominio compartidos con el flujo anterior. Los ZIP públicos de [Compra Ágil](https://datos-abiertos.chilecompra.cl/descargas/compra-agil) se guardan como `data/raw/chilecompra/cotizaciones_compra_agil/COT_2025-MM.zip`. Se reutilizó mayo por SHA-256. La fecha previa consta a nivel de día, sin ETag inventado. Se conservan los originales y un JSON por archivo con procedencia, fecha, tamaño y hash, además de ETag y última modificación cuando se recibieron.
- Se verifican tamaño de la descarga, lectura completa de los miembros ZIP con CRC, cabeceras sin duplicados, esquema esperado y conteo al releer metadatos. Se leen ambos CSV de cada mes como texto por nombre en bloques de 8 MiB y se comprimen con Zstandard sin extraerlos a disco. Los archivos temporales terminados se vinculan al destino sin sobrescribir originales. Datos preexistentes incompatibles detienen el flujo. Para una nueva versión hay que separar el corte antes de recalcular. Las direcciones públicas pueden cambiar de contenido.
- De enero a septiembre hay 30 columnas. De octubre a diciembre se añaden `NombreOOPP`, `FechaAceptacionOCProveedor`, `ConsideraRequisitosMedioambientales` y `ConsideraRequisitosImpactoSocialEconomico`. Se preservan los esquemas y se usan campos comunes. En octubre también cambia la denominación observada de «OC Emitida» a «Proveedor seleccionado». No se infiere emisión desde esa etiqueta.
- Se estimaron 2–4 GB adicionales con 15 GiB disponibles. Los 12 ZIP suman 1.104.265.421 bytes, de los cuales 72.652.257 ya estaban en mayo. Los Parquet de cotizaciones ocupan 741.597.151 bytes y las 22 tablas del piloto unos 4,1 MB. Se conserva el [directorio oficial](https://transparenciachc.blob.core.windows.net/oc-da/Instituciones_compradoras.zip) junto a las referencias de 2026-12-12. El almacenamiento adicional total es de aproximadamente 1,78 GB decimales.

### Versiones reproducidas

Los ETag de OC se registran en `cortes_oc`. Las versiones de las dos listas están en el [EDA](eda_ordenes_de_compra_2025.md). El directorio consultado tiene SHA-256 `54c06e331fb3b9fcdfe7c9635a012d54bd5615add1a4fd1f5a03ec373140a908`.

| Publicación | Filas originales | Solicitudes distintas | SHA-256 del ZIP |
|---|---:|---:|---|
| 2025-01 | 1.338.339 | 60.771 | `a37343575b196dc3f51a3a76e13a77bb8c911430e7cdfe46d492e597ab798d2f` |
| 2025-02 | 1.215.069 | 57.895 | `7c31de80f239b7276222cd6f6bd7f82aa194261caf76898d07a3e18537b87da1` |
| 2025-03 | 1.307.096 | 76.416 | `726487dee6a983df8c11f1242f01cdddd13be00cb6990cee102c2d29dda3746b` |
| 2025-04 | 1.303.068 | 82.576 | `84dc947940235aee03532bf3cf72967350b9671825a2f55e02581766c8e7e080` |
| 2025-05 | 1.159.956 | 71.934 | `1469e65b8e98899f3e66ceea559f3f5b6f455c60a5511af2f2e7a54c87f91765` |
| 2025-06 | 1.147.957 | 73.364 | `07d85035dec7c7d9a5edbd980bd5953453ba1d2253434aeeb6a39f562e600833` |
| 2025-07 | 1.305.939 | 77.866 | `21a4b10b120f2eaff2301de136f35323f90e0ea6fe2b565b705a5bcbef9602e5` |
| 2025-08 | 1.230.039 | 78.669 | `1cf65a92cf599ad5cf0da70a8af577075bc262e97aec3fe7baf0319029bea183` |
| 2025-09 | 1.065.334 | 71.564 | `3bbcfea14e97032d2127a6c2f7b39d59fe1c86a633d71ab7445ac9f5b2295989` |
| 2025-10 | 1.358.203 | 93.446 | `597db9d77da3829de5c7ee1374eca36119fe677ed144bc0259e9c2963e0574d1` |
| 2025-11 | 1.215.453 | 90.494 | `e11972d5f9f68e1010d73d8b870b9e3c51a6fadef5e200906bdbc30b42ed32d4` |
| 2025-12 | 914.647 | 62.040 | `7a737e4828dfef999e41a55b99be3b1171f7a635367cd47a73d0e7841bad0161` |

En 14.561.100 filas se encontraron 897.035 códigos de solicitud y 361 fechas de publicación. No hubo claves de solicitud repetidas entre meses, cambios de estado entre particiones ni estados distintos dentro de un mismo código. No aparecen publicaciones del 31 de enero, 28 de febrero ni 30 y 31 de mayo. Se desconoce si faltan registros o no hubo respuestas de esas fechas. Las particiones no constituyen un padrón de todas las oportunidades.

## Modelo local

[Construcción](../src/chile_procurement/analysis/accesibilidad/base.py) y [agregaciones](../src/chile_procurement/analysis/accesibilidad/metricas.py). Cada nombre corresponde a un Parquet en `data/processed/accesibilidad/2025/`. Los códigos se conservan como texto y las cuotas como fracciones entre cero y uno.

| Tabla | Grano y relación |
|---|---|
| fuentes, particiones, cortes_oc | Un archivo original COT o directorio, un mes COT y un mes OC, respectivamente. Metadatos para replicar y auditar. |
| solicitudes | Una fila por CodigoCotizacion. Cabecera, fechas, estado, unidad y organismo del directorio, diagnóstico de identificación y selección. |
| productos | Par solicitud–código solicitado, con filas originales. Se recuperan todos los productos de la solicitud antes de decidir si es de un código. |
| participaciones | Par único solicitud–alias de proveedor válido. Se mantienen las marcas distintas dentro del par. |
| referencias | Par solicitud–CodigoOC y estados observados en COT. Permite varias órdenes. |
| ordenes | Una cabecera por Codigo de OC. Incluye las órdenes referenciadas y las AG con los productos de interés enviadas en 2025 para la demanda independiente. |
| lineas_agrupadas | Una fila por OC–producto de interés, neto nulo cuando la OC no supera los filtros. |
| enlaces | Una comprobación por solicitud–producto de interés–OC referenciada. Registra correspondencias, días y estado posterior. |
| cohortes | Una fila por solicitud–producto de interés. Población, resultado, plazo común y neto cuando corresponde. |
| anual, mes, region, resultado | Producto y población, solos o con el desglose indicado. `unico` es la base principal, `multiple` la complementaria y `total` su unión. No sumar estas tres vistas. |
| intensidad | Frecuencia exacta por número de participantes dentro de cada producto y población. |
| unidad, organismo | Producto y comprador para la población principal. Una fila sin código agrupa cobertura desconocida y no representa una entidad. |
| proveedores, actividad | Producto–alias y distribución conjunta por número de participaciones y meses en la base principal. |
| comparacion_hhi, solapamiento | Una comparación por producto sobre solicitudes valorizadas y un cruce de los conjuntos de participantes de ambos productos. |

Se recuperaron 508.026 filas completas de 27.456 solicitudes objetivo, 39.525 pares solicitud–producto y 169.098 pares solicitud–proveedor válido, incluidos múltiples productos e identificaciones parciales. No hubo solicitudes que contuvieran simultáneamente ambos productos objetivo en este corte. Se detectaron 262.873 repeticiones al proyectar los once campos de control, no necesariamente duplicados exactos de la fila fuente. Una repetición puede corresponder a ítems, llamados o versiones. Se conservan todas las filas de origen y solo se colapsan las relaciones con clave definida. No se suma MontoTotal de COT.

**Identidad y privacidad.** Se valida el dígito verificador y se utiliza HMAC-SHA256 sobre la representación normalizada, compartida entre meses, proveedores en COT y sucursales en OC. La clave aleatoria de 32 bytes se crea en `data/private/accesibilidad.key` con permisos 0600. Para mantener los mismos alias debe conservarse de forma privada. El cálculo se detiene si faltara la clave de resultados preexistentes. Los originales contienen datos personales. Los alias siguen siendo seudónimos. No publicar los archivos de datos, alias, claves ni relaciones individuales. Solo se divulgan agregados con atribución al publicador.

**Directorio.** Las 7.572 unidades del archivo tienen clave única. Se relaciona CodigoUnidaddeCompra con Código Unidad de Compra para obtener Codigo Institución y Región Unidad de Compra. La región corresponde a la unidad, no necesariamente al despacho. Se evita depender de una OC para conocer el organismo. En el universo principal se identifican 1.511 y 1.756 unidades, y 673 y 783 organismos, respectivamente. Faltan 158 y 371 claves de unidad. Otras 1 y 64 solicitudes tienen clave sin correspondencia. Entre referencias con organismo cotejable, las 4.658 y 14.040 coinciden con CodigoOrganismoPublico. La versión del directorio es posterior a 2025 y una coincidencia actual no certifica toda la vigencia histórica.

## Cálculo y límites

1. **Participación.** Se cuenta una vez a cada proveedor por solicitud. No se observa una clave inequívoca de oferta, admisibilidad ni historia completa de llamados. Nueve filas de siete solicitudes del universo objetivo tienen identificación inválida o incompleta. En la base de un código afectan tres solicitudes de cada producto. El campo `solicitudes` las incluye y `n` cuenta solo identificaciones completas. No se asigna cero a los faltantes. Todas las filas objetivo muestran MiPyme, por lo que no se compara tamaño empresarial.
2. **Distribución.** Para cada solicitud se cuentan participantes distintos. Se informa media, desviación estándar con divisor n, percentiles interpolados en (n − 1) × p y RIC = P75 − P25. La fracción con uno divide las solicitudes de un participante por n. Se repiten las medidas por mes de publicación, región, unidad y organismo. Son descripciones del conjunto registrado. No se presume muestreo aleatorio ni se realizan inferencias causales.
3. **Recurrencia y concentración.** Por alias se cuentan solicitudes, meses distintos y compradores identificados distintos. La recurrencia de solicitudes exige al menos dos participaciones, mientras la continuidad entre meses exige meses distintos. HHI = 10.000 × suma de cuotas al cuadrado. Para participación, la cuota es pares del actor / pares totales. Para valor se usa neto del actor / neto total. En la comparación vinculada se limita también el primer denominador a exactamente las solicitudes con neto, conservando a quienes no fueron seleccionados. No se consolidan grupos económicos.
4. **Selección.** Una marca positiva única sin negativos del mismo actor, sin identidades incompletas ni valores desconocidos y con estado OC Emitida o Proveedor seleccionado es selección coherente. Positivos de varios actores o ambas marcas para un actor se consideran contradictorios. Una marca positiva única con estado incompatible se separa como discordancia. Si falta evidencia de selección, las referencias a OC o estados de selección quedan sin verificar. Las cerradas sin resultado quedan pendientes y las desiertas y canceladas sin otras señales se distinguen. La ausencia de una marca positiva no equivale a perder.
5. **Confirmación.** Se busca cada referencia por código en 23 meses de órdenes. Se exige una sola OC, sin compartirla entre solicitudes, tipo AG, identidad seleccionada coincidente con RutSucursal, unidad coincidente, código presente y envío dentro de la ventana. No se exige recepción para verificar la emisión observada mediante envío. De 5.304 y 15.054 referencias principales se localizaron 4.780 y 14.400 respectivamente. Las coincidencias de producto fueron 4.780 y 14.399, de unidad 4.659 y 14.090 y de selección y proveedor 4.541 y 13.577. Estos últimos controles son marginales y no se restan secuencialmente. Hubo 194 y 243 solicitudes con varias órdenes. Los enlaces múltiples permanecen auditables sin atribuirles ventas en el análisis estricto.
6. **Seguimiento y censura.** Desde el cierre hasta FechaEnvio se cuentan días calendario. Se usa el mayor plazo común observable hasta el 30-11-2026, dado que diciembre de 2026 está incompleto. El máximo cierre de las solicitudes objetivo fue 10-01-2026. La ventana inclusiva es de 0 a 324 días. Los máximos confirmados fueron 199 y 126 días. La sensibilidad a 30 días se reproduce filtrando enlaces estrictos por días y población principal. Se desconocen los cambios de COT posteriores al extracto y los estados de OC posteriores al corte. La ventana iguala exposición al envío, no antigüedad del estado posterior ni tiempo hasta el pago.
7. **Estado posterior y neto.** En tóner se observaron 2.605 recepciones conformes, 1.649 aceptadas, 11 solicitudes de cancelación, 2 enviadas y 1 en proceso. En catering, 8.025, 4.934, 12, 86 y 6 respectivamente. Solo los dos primeros estados entran al filtro monetario. Se aplican las listas oficiales, cabecera positiva, CLP homogéneo, netos completos, conciliación de la OC completa dentro de 1 CLP y ausencia de líneas negativas. Se suma únicamente el neto de líneas del producto, sin imputar ajustes. En catering quedaron fuera tres órdenes de otra moneda y dos descuadradas. La demanda anual independiente sigue esos mismos criterios sobre OC enviadas en 2025, agrupadas por los códigos de la orden. No se suma con el neto vinculado.
8. **Sesgo.** Solo se estima confirmación entre selecciones coherentes y proporción de estados aceptados o con recepción entre confirmadas. La exclusión de múltiples órdenes, compradores sin código, conflictos y referencias no encontradas puede favorecer procesos de trazabilidad más sencilla. Las solicitudes pendientes no son derrotas. Los resultados vinculados no se generalizan a todas las respuestas ni a todas las compras públicas.

## Validación y asuntos pendientes

El [verificador](../src/chile_procurement/analysis/accesibilidad/verificar.py) lee independientemente los CSV originales con la biblioteca estándar, valida identidades por módulo 11, reconstruye solicitudes y participaciones en SQLite en memoria y contrasta recuentos, medianas, HHI y selecciones anuales y mensuales. Reconstruye las coincidencias estrictas de un código desde las OC originales, contrasta estado, suma de netos incluidos y HHI monetario. Las [pruebas sintéticas](../src/chile_procurement/analysis/accesibilidad/test_piloto.py) incluyen versiones de esquema, reordenamiento de columnas, idempotencia, alias, contradicciones, denominadores y múltiples órdenes.

La API v2 sigue pendiente de aclaración por HTTP 403 mediante [soporte oficial](https://ayuda.mercadopublico.cl/). No se hicieron nuevas llamadas. La vía de [recuperación de Convenio Marco](accesibilidad_comercial.md#5-convenio-marco) requiere comprobar la vigencia de cada maestra. No se reclasificaron transacciones.
