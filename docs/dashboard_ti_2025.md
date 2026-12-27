# Dashboard de demanda TI institucional 2025

El MVP permite explorar las compras públicas de TI por tipo de institución, producto, rubro, mes, región y comuna. El servidor utiliza la base DuckDB local en modo de solo lectura y solo escucha en `127.0.0.1`. No requiere un servicio de BI ni un proveedor externo.

## Reproducción

Desde la raíz, con el entorno `.venv-dbt` y las fuentes locales descritas en el [README](../README.md), se construye la base y se inicia la aplicación.

```bash
.venv-dbt/bin/python -m chile_procurement.warehouse.construir
.venv-dbt/bin/python -m chile_procurement.dashboard
```

Abrir `http://127.0.0.1:8765` en el navegador. Se puede seleccionar otro puerto con `--puerto`. `Ctrl+C` detiene el servidor. DBeaver puede consultar los mismos modelos `marts` y debe reconectarse luego de una nueva publicación de DuckDB.

### Navegación y métricas

- Resumen del mercado con indicadores, serie mensual, comparación de tipos, productos y territorio.
- Compradores con navegación por tipo, organismo, unidad, orden, productos de la orden e ítems originales. La selección y los filtros se mantienen al bajar y regresar por la ruta de navegación. Cada organismo permite consultar la evidencia de su clasificación.
- Productos y territorio con filtros combinados, subtotales y cobertura de órdenes monetariamente elegibles y comunas verificadas. La vista de comuna conserva los casos sin dato.
- Las cifras se recalculan desde `marts.detalle_tipo_ti` al aplicar los filtros. Se usa `count(distinct orden)` para órdenes y `count(distinct organismo)` para entidades. El neto se suma sobre los productos seleccionados con importe elegible y se muestra en millones de CLP nominales. El monto se conserva como decimal en DuckDB y la interfaz lo redondea para facilitar su lectura.
- Cada mes está presente en la serie. Sin actividad, los conteos son cero. Sin importe elegible, el monto queda vacío. Las comparaciones se limitan a 2025.

### Ver el producto específico

Seleccionar un código de producto en el resumen o en la vista **Productos y servicios** abre las líneas de compra que explican esa categoría. La tabla pagina de 50 en 50 los ítems y conserva los filtros de institución, mes, rubro y territorio. También se puede abrir una OC y elegir uno de sus códigos de producto.

El modelo `marts.lineas_ti` contiene el `IDItem`, las especificaciones originales `EspecificacionComprador` y `EspecificacionProveedor`, cantidad, unidad de medida, moneda del ítem, precio unitario y neto publicado. El neto elegible hereda los criterios monetarios de la OC completa. El precio y neto publicados se muestran en la moneda de origen y los textos permiten buscar marcas o modelos cuando están registrados. No se infiere una marca, modelo o SKU que el texto no indique. Las especificaciones son texto libre y pueden contener información de contacto, por lo que la consulta es exclusivamente local.

Por ejemplo, el código de impresoras multifunción `43212110` reúne 11.021 ítems de 7.436 órdenes. En el buscador de especificaciones se puede escribir un nombre de marca, modelo o característica. La búsqueda filtra los ítems visibles y deja los indicadores superiores en el corte de mercado definido por los selectores. El código de orden de cada fila permite abrir su detalle. Los importes de línea se concilian por orden y producto con la capa analítica, y las cantidades se conservan en su unidad publicada. En las líneas con unidad Global, la cantidad puede representar el importe de un contrato o suministro agregado cuando el precio publicado es un peso. La interfaz señala estos casos y la cantidad física requiere evidencia en las especificaciones.

## Naturaleza contractual y concepto de cobro

Los códigos ONU agrupan compras, arriendos, licenciamiento y prestaciones de servicios. El modelo `marts.detalle_lineas_ti` clasifica cada ítem por señales textuales explícitas en las especificaciones, con reglas versionadas en [la macro semántica](../dbt/macros/naturaleza_ti.sql). La clasificación es una inferencia analítica revisable y conserva la evidencia disponible. Las categorías son Compra de bienes, Arriendo, Servicios, Licencia o suscripción, Mixta o ambigua y Sin evidencia suficiente. Renovación explícita es un atributo independiente.

Las especificaciones del comprador y proveedor se evalúan por separado; señales incompatibles quedan como mixtas o ambiguas. El título de la OC se emplea como contexto cuando todos sus ítems originales pertenecen a un único código TI. La clasificación se amplía con `marts.contexto_licitacion_ti`, con una fila por licitación, organismo, unidad y producto. Se usa la referencia `CodigoLicitacion` publicada en la orden y se exige coincidencia exacta de los códigos de licitación, organismo, unidad y producto. Las ofertas repetidas se deduplican. La descripción del producto licitado se evalúa antes de recurrir a su título; el título de una licitación solo sirve como contexto si la licitación contiene un único producto. Los casos con descripciones incompatibles permanecen ambiguos. Las fuentes locales de licitaciones cubren 2025; una referencia anterior puede carecer de evidencia local.

El concepto de cobro se infiere de expresiones como cargo fijo, costo variable o copias. Si un ítem de cobro por copias está vinculado a un contrato de arriendo explícito, la naturaleza contractual es Arriendo y el concepto de cobro permanece separado. Un contrato puede tener ambos cargos. El filtro de naturaleza y el de concepto de cobro recalculan los indicadores desde el grano ítem; al agrupar, las órdenes y organismos se cuentan una sola vez por selección y los importes se suman por línea elegible. Por eso el número de órdenes por modalidad puede solaparse.

Los resultados se verificaron para las órdenes `1057476-1879-SE25` (arriendo de 44 impresoras, cargo variable y fijo), `1113265-85-SE25` (arriendo con cargos variables según licitación `1113265-4-LE25`), `1261592-8987-SE25` (copias y cargos fijos de la licitación de arriendo `1261592-13-LR25`) y `1126920-5560-SE25` (renovación de arriendo). Se conservaron exactamente los montos de cada ítem. El modelo de licitaciones tiene 10.488 claves únicas y la unión conserva 102.344 ítems.

| Naturaleza inferida | Ítems TI | Ítems impresoras multifunción `43212110` | Neto impresoras (millones CLP) |
|---|---:|---:|---:|
| Arriendo | 12.885 | 4.732 | 10.610,94 |
| Compra de bienes | 3.649 | 559 | 521,63 |
| Servicios | 6.962 | 462 | 2.010,52 |
| Licencia o suscripción | 9.108 | 2 | 5,14 |
| Mixta o ambigua | 917 | 373 | 1.340,91 |
| Sin evidencia suficiente | 68.823 | 4.893 | 4.648,18 |
| **Total** | **102.344** | **11.021** | **19.137,32** |

En el total TI, 32.604 ítems (31,9 %) tienen una modalidad específica inferida. En impresoras multifunción son 5.755 (52,2 %). Las cifras se reproducen con `SELECT naturaleza, count(*), sum(neto_ti_clp) FROM marts.detalle_lineas_ti GROUP BY naturaleza`, y filtrando por código de producto para el segundo corte. La clasificación por reglas tiene cobertura parcial; no se ha estimado su precisión con una muestra etiquetada independientemente. Las cantidades físicas requieren interpretar la unidad de medida y el concepto de cobro.

## Ítems compuestos y montos atribuibles

El código ONU describe el ítem registrado, incluso cuando su especificación enumera varios bienes por un único precio. La [regla de composición](../dbt/macros/composicion_ti.sql) identifica listas cuantificadas con dos o más familias de bienes reconocibles y kits explícitos de teclado y mouse. Los listados con indicios insuficientes se marcan para revisión. La categoría «Sin señal de composición» incluye posibles conjuntos que las expresiones actuales aún no detectan.

El filtro **Composición** permite examinar los ítems compuestos y los listados por revisar. El monto publicado se conserva en el código original y se muestra por separado como monto del conjunto, también en el ranking de productos. La asignación del importe a cada componente requeriría precios desagregados. Las familias detectadas son menciones textuales, sin cantidades ni precios imputados.

Por ejemplo, la orden `2380-1716-AG25` contiene un solo ítem de Teclados (`43211706`) por $5.500.000 netos. El título identifica adquisición de equipamiento informático y las especificaciones enumeran power banks, micrófonos, cámaras web, teclados, mouse, lápices digitales y discos de almacenamiento. Se clasifica como Compra de bienes y Compuesto detectado. Dentro del código Teclados se detectaron 518 ítems compuestos por $149.064.805 netos elegibles. En todo TI se detectaron 691 compuestos por $322.612.586 y 22 listados por revisar por $43.173.652. La cobertura de detección depende de las expresiones reconocidas y requiere validación manual para estimar precisión.

## Vendedores TI 2025

La vista **Vendedores** ordena los proveedores por monto neto elegible o por órdenes. Se puede combinar el filtro de vendedor con producto, naturaleza de adquisición, composición, mes, tipo institucional y territorio, y abrir las órdenes e ítems del vendedor. Los indicadores incluyen compradores activos, diversidad de productos, importe elegible, monto de conjuntos y cobertura monetaria. El universo es la demanda TI institucional de 2025.

`marts.dim_vendedor_ti` mantiene una fila por `proveedor_key` HMAC de los proveedores observados. Se muestran denominaciones empresariales de las OC con forma societaria reconocible y nombre consistente, razones sociales únicas de las licitaciones locales vinculadas por código y RUT, y denominaciones públicas puntuales corroboradas mediante la [referencia versionada](../dbt/seeds/referencias/empresas_ti_verificadas.csv). Los códigos y RUT originales permanecen en las fuentes privadas y no se exponen en el dashboard. Los nombres sin corroboración suficiente mantienen su alias. Los códigos de proveedor se mantienen separados aun cuando sus denominaciones coincidan.

De 5.770 proveedores observados, 4.650 tienen una denominación visible (4.157 con forma societaria publicada, 490 corroborados por licitaciones locales y 3 con evidencia oficial documentada). Los otros 1.120 permanecen seudonimizados. Los nombres son los de los proveedores registrados ante ChileCompra y pueden diferir de la marca comercial. La fuente y el nivel de evidencia se muestran en la tabla. Para reconstruir el ranking se agrupa el detalle por `proveedor_key` y se cuentan órdenes y organismos distintos, sumando únicamente el neto elegible de los ítems seleccionados.

Ejemplos de denominaciones corroboradas en Mercado Público incluyen [IDEMIA Identity & Security Chile](https://www.mercadopublico.cl/PurchaseOrder/Modules/PO/DetailsPurchaseOrder.aspx?codigoOC=1186229-72-SE22) y [Opciones S.A. Sistemas de Información](https://ofimaticav4.mercadopublico.cl/ofimatica4/marketplace/seller/profile/shop/64499-5802370). Los totales de ranking se obtienen del corte local de 2025.

## Clasificación ampliada

La [seed institucional](../dbt/seeds/referencias/tipos_institucionales_2025.csv) conserva la asignación por código y su fuente. Los modelos `marts.clasificacion_ti` y `marts.detalle_tipo_ti` incluyen el sector publicado, la evidencia y la vigencia. El sector residual corresponde al directorio de diciembre de 2026 y requiere corroborar su aplicabilidad a 2025.

La ampliación incorpora 342 municipalidades mediante la Resolución 15 de SUBDERE (FIGEM 2025). Los cinco grupos de la resolución enumeran 345 municipios. Se contrastaron los nombres del organismo en las órdenes y el directorio local, normalizando mayúsculas, acentos, espacios y los prefijos completos «I. Municipalidad de» e «Ilustre Municipalidad de». Las 339 coincidencias exactas se exigieron únicas por nombre normalizado. Se revisaron manualmente tres variantes de nombre, Las Guaitecas, Torres del Pain y comuna de El Bosque. Los departamentos y las corporaciones municipales se mantienen con su sector de referencia hasta corroborar su tipo específico. [Resolución 15, SUBDERE, 2025](https://www.sinim.gov.cl/desarrollo_local/figem/archivos/RESOLUCION_15_de_SUBDERE_DISTRIBUYE_FIGEM_2025.pdf#page=3)

Se añadieron 18 servicios locales de educación y 70 servicios y agencias públicas, contrastando las denominaciones del directorio con capítulos identificables de la Ley de Presupuestos 2025. Se excluyeron los casos donde la identidad o naturaleza requería una verificación adicional. [Ley de Presupuestos 2025](https://www.dipres.gob.cl/598/articles-363446_doc_pdf.pdf)

Las 54 delegaciones presidenciales se identificaron por código a partir de los nombres observados, los listados regionales y provinciales del Ministerio del Interior y los artículos 1 y 3 de la Ley 19.175 vigente en 2025. [Ley 19.175](https://www.bcn.cl/leychile/Navegar?idNorma=243771&idVersion=2025-04-01) · [Delegaciones regionales](https://interior.gob.cl/regionales/) · [Delegaciones provinciales](https://interior.gob.cl/provinciales/)

El corte inicial de 73 asignaciones permanece descrito en el [informe histórico](demanda_ti_por_tipo_2025.md). Los nuevos grupos cambian los subtotales por tipo, mientras que la reconstrucción nacional debe conservar todas las órdenes, organismos, productos, cobertura y monto del corte original.

## Resultados de la clasificación ampliada

La publicación validada contiene 557 organismos asignados específicamente con evidencia de 2025 (49,9 % de 1.116). Esos organismos explican 43.945 órdenes (64,5 % del total) y $378.642 millones netos elegibles (73,7 % del total). Otros 558 organismos mantienen su sector del directorio y uno tiene sector ambiguo. La asignación específica aumentó desde 73 organismos a 557, incorporando 484 códigos.

| Tipo institucional | Organismos | Órdenes | Neto elegible (millones CLP) |
|---|---:|---:|---:|
| Municipalidades | 342 | 27.761 | 71.227 |
| Sector salud | 224 | 12.539 | 53.087 |
| Universidades estatales | 18 | 7.301 | 18.444 |
| Servicios y agencias públicas | 70 | 4.370 | 242.624 |
| Otros del directorio | 201 | 3.706 | 19.841 |
| Fuerzas Armadas y policías | 8 | 3.320 | 30.608 |
| Ministerios y subsecretarías | 38 | 2.671 | 36.792 |
| Servicios y otros del Gobierno Central | 35 | 1.636 | 15.291 |
| Sector municipal | 50 | 1.455 | 6.483 |
| Servicios locales de educación pública | 18 | 761 | 5.113 |
| Sector obras públicas | 29 | 744 | 6.898 |
| Sector legislativo y judicial | 11 | 710 | 2.554 |
| Gobiernos regionales | 16 | 600 | 2.947 |
| Delegaciones presidenciales | 54 | 340 | 346 |
| Órganos autónomos de justicia | 1 | 141 | 1.148 |
| Sector ambiguo | 1 | 76 | 138 |
| **Total** | **1.116** | **68.131** | **513.543** |

La tabla se reproduce con `SELECT * FROM marts.resumen_tipo_ti ORDER BY ordenes DESC`. Los importes de cada fila se redondean a millones para su presentación. La orden de integración de sistemas del Registro Civil continúa explicando el 37,5 % del monto total de TI y ahora pertenece a Servicios y agencias públicas.

Por ejemplo, portátiles (`43211503`) en Biobío registran 352 órdenes de 32 municipalidades con $528,54 millones netos y 77 órdenes de una universidad estatal con $121,85 millones netos. El primer corte histórico reunía 361 órdenes de 33 entidades del sector municipal; la diferencia corresponde a la clasificación ampliada y se conserva en el sector residual.

## Validación

```bash
.venv-dbt/bin/python -m unittest tests.dashboard.test_consultas
.venv-dbt/bin/python -m chile_procurement.dashboard.verificar
```

La segunda verificación requiere conservar los Parquet del informe inicial en `data/processed/demanda_ti/2025/`. Contrasta las cifras nacionales y por código de producto contra esas salidas, y recalcula los filtros y los meses mediante conjuntos de Python y sumas `Decimal`. La construcción de dbt verifica, además, unicidad y conciliación monetaria del detalle. El 27 de diciembre de 2026, la publicación ampliada pasó 170 nodos (64 modelos, 14 seeds, 91 pruebas y 1 hook) y conserva 78.851 pares únicos de orden y producto y 102.344 ítems. Se verificaron también los 11.021 identificadores y textos de impresoras multifunción mediante lectura independiente de los Parquet originales. Se contrastaron las órdenes individuales del corte previo, 378 productos, seis filtros y los doce meses de cada filtro. Se confirmó además en Chrome la navegación con producto y región seleccionados hasta la orden y el retorno con filtros conservados. La ampliación semántica pasó la construcción completa de 175 nodos antes de incorporar el contexto y las 12 pruebas/nodos seleccionados de líneas y contexto, más 8 en su refinamiento final. Se verificaron 102.344 ítems únicos, seis categorías y filtros combinados de naturaleza y cargo variable con Python independiente, así como 18 pruebas unitarias y la navegación de producto a arriendo y cargo variable en Chrome. La ampliación de composición y vendedores pasó 10 nodos seleccionados y después 13 nodos al incorporar fuentes de nombres; el proyecto contiene 67 modelos, 15 seeds y 101 pruebas dbt. Se comprobaron además 21 pruebas unitarias y la navegación en Chrome desde composición y ranking de vendedores hasta la orden.
