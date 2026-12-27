# Especificación del estudio de compras públicas de TI institucional de 2025

## Objetivo y preguntas

Describir la demanda observada de TI institucional en Mercado Público durante 2025 **por tipo de entidad compradora**. El estudio compara qué compran las universidades, los ministerios, las municipalidades y los demás grupos institucionales, cuánto compran, cómo cambia ese volumen mes a mes y en qué territorios se registra. Permite empezar por un tipo de entidad y examinar su composición de compras, o seleccionar un producto y comparar la demanda entre tipos. Los códigos de los organismos y sus unidades se utilizan para clasificar, contar entidades distintas, ubicar las órdenes y verificar resultados.

| Pregunta | Desglose requerido | Resultado esperado |
| --- | --- | --- |
| ¿Qué tipos de entidades compran? | Tipo institucional y, como referencia, sector publicado por ChileCompra | Comparar la participación de universidades, ministerios y subsecretarías, servicios públicos, municipalidades e instituciones de salud, entre otros grupos |
| ¿Qué compra cada tipo? | Rubro TI, clase y código de producto o servicio | Medir la mezcla de productos y servicios de cada grupo institucional |
| ¿Cuánto compra? | Órdenes únicas, monto neto CLP elegible y, cuando se valide, cantidad registrada por producto y unidad de medida | Distinguir frecuencia, valor y volumen físico |
| ¿Cuándo compra cada tipo? | Año 2025 y mes de envío | Comparar la evolución mensual y cuántas entidades de cada tipo estuvieron activas |
| ¿Dónde compra cada tipo? | Región, comuna y evidencia de ubicación de la unidad compradora | Comparar la distribución territorial de cada grupo y medir la cobertura comunal |

## Población, fuentes y trazabilidad

- **Período.** Órdenes enviadas entre el 1 de enero y el 31 de diciembre de 2025 con estado aceptada o con recepción conforme. La fecha de envío define el mes y la serie contiene los doce meses.
- **Ámbito TI.** Se aplica la regla aprobada del catálogo de ChileCompra. Comprende 43 clases de software, servicios informáticos, hardware y redes, más el producto `26121609` Cable de redes. El código de producto o de clase gobierna la inclusión. Cada excepción debe documentar código, motivo y efecto sobre la cobertura. Servicios de internet catalogados en una clase seleccionada, como `81112101`, entran por esa regla. [Regla operativa](business_understanding.md#alcance-del-estudio-ti)
- **Fuentes.** Las órdenes masivas de ChileCompra aportan cabeceras y líneas. El catálogo aporta códigos y nombres de producto. El directorio de instituciones aporta sector. Las licitaciones de las descargas locales de 2025 aportan evidencia de comuna. La referencia CUT de SUBDERE permite validar nombres y códigos territoriales. Los resultados deben registrar las versiones de las fuentes utilizadas y conservar los códigos que permiten volver a la orden, al comprador y al producto.
- **Cobertura observada.** El corte verificado contiene **68.131 órdenes**, **1.116 organismos**, **378 códigos de producto o servicio con actividad** y las **16 regiones**. Hay monto neto TI elegible para **62.413 órdenes** y comuna identificada para **54.199**. Las cifras de cada análisis se acompañan de los denominadores que corresponden al filtro aplicado. [Informe y reproducción del corte](demanda_ti_2025.md)

## Quién compra

### Tipo de institución como nivel de análisis

El tipo de institución agrupa las compras de organismos de la misma naturaleza. El organismo se identifica por `CodigoOrganismoPublico` y la unidad que emite la orden por `CodigoUnidadCompra`. Se conservan ambas claves para el cruce y la auditoría. Por ejemplo, varias facultades o campus de una universidad pueden emitir órdenes. Todas contribuyen al grupo Universidades y, al medir entidades activas, esa universidad cuenta una vez por filtro.

Cada organismo debe disponer de estos campos para 2025:

| Campo | Contenido y uso |
| --- | --- |
| Sector publicado | Etiqueta original del directorio de ChileCompra, conciliada por código de institución. Permite reproducir un corte amplio y auditar cambios posteriores |
| Tipo institucional | Categoría analítica mutuamente excluyente, respaldada por una referencia que identifique al organismo |
| Subtipo o dependencia | Desglose adicional cuando esté documentado. Por ejemplo, dependencia ministerial de un servicio, o tipo de entidad de salud. Permite filtrar por familia administrativa sin cambiar el tipo principal |
| Fuente y vigencia | Referencia consultada y fecha o período aplicable. Distingue evidencia válida para 2025 de una composición observada en un directorio posterior |
| Estado de clasificación | Verificado, pendiente, ambiguo u otro estado documentado. Los casos sin resolución se mantienen en las cifras con su estado visible |

La taxonomía inicial debe permitir distinguir **universidades estatales**, **ministerios y subsecretarías**, **servicios y agencias públicas**, **municipalidades**, **gobiernos regionales**, **instituciones de salud**, **Fuerzas Armadas y policías**, **organismos legislativos y judiciales** y **otros organismos**. Es una propuesta de categorías para revisar con las instituciones observadas. La regla para entidades de salud o fuerzas de seguridad que además dependen de un ministerio debe registrar el tipo específico y la dependencia por separado. Las universidades y otros organismos se identifican mediante referencias verificables, con el nombre como ayuda para buscar casos.

### Diagnóstico del directorio

El cruce exploratorio usó `Codigo Institución` del directorio local, agrupando previamente los sectores distintos por código y conservando como ambiguo cualquier código con más de un sector informado. Los 1.116 organismos del estudio tuvieron coincidencia. Un organismo, con 76 órdenes, tuvo más de un sector. El directorio es un corte posterior a 2025, por lo que la clasificación derivada requiere revisar la vigencia.

| Sector publicado | Organismos TI | Órdenes TI |
| --- | ---: | ---: |
| Municipalidades | 392 | 29.216 |
| Gobierno Central y universidades, agrupados en la fuente | 246 | 17.156 |
| Salud | 225 | 12.902 |
| Otros | 202 | 3.728 |
| Fuerzas Armadas, etiqueta `FFAA` | 8 | 3.320 |
| Obras Públicas | 30 | 882 |
| Legislativo y Judicial | 12 | 851 |
| Sector ambiguo | 1 | 76 |
| **Total** | **1.116** | **68.131** |

La etiqueta `GOB. CENTRAL, UNIVERSIDADES` impide distinguir directamente universidades y ministerios. También hay organismos policiales en la etiqueta `FFAA` del directorio. El [análisis por tipo institucional](demanda_ti_por_tipo_2025.md) aplica una primera correspondencia por código a 73 organismos, entre ellos las 18 universidades estatales y 38 ministerios y subsecretarías. Los grupos sin correspondencia específica mantienen el sector del directorio como referencia, con las limitaciones de su fecha y alcance. El [dashboard](dashboard_ti_2025.md) utiliza la correspondencia ampliada con evidencia de 2025.

## Qué compra y cuánto

La jerarquía utilizada para explorar la demanda es **rubro TI → clase del catálogo → código de producto o servicio**. Por ejemplo, Hardware → Impresoras → Impresoras multifunción `43212110`. Los rankings por clase sirven para dimensionar una familia. Los rankings por código muestran qué se compra dentro de ella. El código de catálogo representa una categoría de compra y puede abarcar distintas marcas, modelos o configuraciones. Las descripciones de línea son evidencia para revisar la composición de un código cuando la distinción sea importante.

| Indicador | Regla de cálculo | Lectura y control |
| --- | --- | --- |
| Órdenes con compra TI | Contar códigos de orden distintos en el filtro aplicado | Mide frecuencia. Una orden con impresoras y portátiles cuenta en ambos productos y una sola vez en el total combinado |
| Entidades activas por tipo | Contar organismos distintos de ese tipo con al menos una orden del filtro | Mide amplitud de la demanda. Una entidad con varias sedes cuenta una vez en el total nacional del tipo. Los conteos por región o mes se recalculan en su propio corte |
| Participación de cada tipo | Dividir sus órdenes únicas o su neto TI elegible por el total de la misma medida con los mismos filtros de producto, período y territorio | Comparar peso relativo y mantener visible el tipo pendiente de clasificación en el denominador |
| Compras por entidad activa | Dividir las órdenes del grupo por sus entidades activas. Para el monto, dividir el neto por las entidades con monto elegible y mostrar ese denominador | Ayuda a interpretar diferencias entre tipos con distinto número de entidades. El promedio monetario puede estar dominado por pocas operaciones |
| Neto TI observado | Sumar el neto publicado de las líneas TI en las órdenes monetariamente elegibles | Pesos chilenos nominales antes de impuestos. Una orden mixta aporta únicamente las líneas incluidas en la selección |
| Cobertura monetaria | Órdenes con al menos una línea elegible del filtro divididas por órdenes distintas del mismo filtro | Debe mostrarse al lado del monto. El subtotal disponible no se extrapola a las órdenes que no califican |
| Compra promedio por orden elegible | Neto TI observado dividido por órdenes con neto en el filtro | Mantiene el mismo universo en numerador y denominador. Conviene leerlo junto a la mediana y el mayor caso cuando se incorporen esas medidas |
| Cantidad registrada | Sumar la cantidad publicada únicamente dentro de un producto y una unidad de medida validados | Mantener unidades, licencias, paquetes y servicios separados. Los registros faltantes o incompatibles se reportan en la cobertura. El ranking transversal usa órdenes o monto |
| Productos distintos | Contar códigos diferentes con actividad en el filtro | Mide amplitud de catálogo. Evitar sumar conteos distintos de grupos solapados |

Para el monto se reutiliza la elegibilidad de la capa analítica. Se exige moneda CLP, conciliación de la orden completa hasta 1 CLP y ausencia de negativos, además de las demás exclusiones vigentes. Se conserva precisión decimal hasta el cálculo final. El neto representa un importe publicado en la orden. La fecha de emisión no permite distribuirlo como pagos o como ejecución presupuestaria. [Método monetario existente](capa_analitica.md)

Ejemplo del corte. Las impresoras multifunción aparecen en **7.436 órdenes de 813 organismos**. El neto de sus líneas suma **$19.137 millones** sobre **6.859 órdenes elegibles**. La cifra más alta por monto corresponde a integración de sistemas y está concentrada en una orden. La comparación comercial requiere ver frecuencia y monto en columnas distintas. [Ranking de productos observado](demanda_ti_2025.md#productos-con-más-compras)

## Cuándo y dónde compra

### Serie mensual

Cada selección de tipo institucional, producto, territorio o mecanismo debe producir una serie enero–diciembre con órdenes distintas, entidades activas, monto elegible y cobertura. Por ejemplo, al seleccionar computadores portátiles y una región, cada mes debe permitir comparar las órdenes y el neto de universidades, municipalidades y otros tipos en esa misma selección. Un mes con cero compras en una partición disponible representa ausencia de actividad observada. Una partición faltante o una selección sin valores monetarios elegibles requiere una marca de cobertura y un monto sin dato, según corresponda.

La lectura mínima debe incluir total anual, evolución mensual, máximo del año y órdenes que expliquen los picos. Se puede comparar enero y diciembre dentro de 2025. El análisis de estacionalidad y crecimiento interanual requiere otros períodos comparables y queda para una etapa posterior.

### Región, comuna y ciudad

La región viene de la unidad compradora informada en cada orden y se valida con su código. El dato comunal se incorpora con código CUT y mediante uno de dos niveles de evidencia. El nivel más directo usa una licitación vinculada con organismo, unidad y región coincidentes. El segundo corrobora el nombre de la ciudad de la orden con la comuna declarada en licitaciones de esa misma unidad, organismo y región. Se conserva el método de identificación. Cuando falta respaldo, la comuna se muestra como **Sin comuna verificada** y la ciudad reportada se mantiene aparte cuando está disponible.

Las órdenes de un tipo de entidad se distribuyen según la ubicación de cada unidad que compra. Si una universidad opera en dos regiones, cada región recibe las órdenes emitidas por las unidades que corresponden a ella. El total nacional del grupo reúne esas órdenes y cuenta a la universidad una sola vez al medir entidades activas. Se informa cobertura comunal por tipo y región. El territorio corresponde a la unidad compradora. Estudiar entrega, instalación o uso en otra localidad requiere datos específicos.

## Diseño de los datos y salidas

La unidad principal para filtrar y asignar dinero será **orden × producto**. Sobre ella se incorporarán la cabecera de la orden, el catálogo, una fila de clasificación institucional válida por organismo para 2025 y una fila territorial por orden. Antes de incorporar cantidad, su verificación se hará a nivel de línea, que conserva la unidad de medida. La misma orden puede aparecer en varios registros del detalle de productos. Los montos se agregan por líneas incluidas y los indicadores de presencia se recalculan con claves distintas después de aplicar filtros.

| Salida | Qué debe permitir |
| --- | --- |
| Resumen del mercado TI de 2025 | Ver totales, cobertura y evolución mensual, con cortes por tipo institucional, rubro y territorio |
| Comparación de tipos institucionales | Mostrar qué tipos concentran la demanda por órdenes y monto, cuántas entidades están activas y cuánto representa cada tipo en la selección |
| Ranking de productos y servicios | Ver qué compra cada tipo y comparar la frecuencia o el monto de un código entre tipos institucionales |
| Serie mensual cruzada | Combinar, por ejemplo, universidades, portátiles y una región para ver los doce meses con los mismos criterios del ranking |
| Vista territorial | Comparar regiones y comunas por tipo institucional y producto, conservar el grupo sin comuna verificada y mostrar cobertura |
| Detalle de respaldo y tablas locales | Rastrear desde los totales hasta la OC, el código de organismo, la evidencia de su tipo y ubicación, el producto y el monto elegible. Entregar tablas Parquet y consultas reproducibles en DuckDB/DBeaver |

La [consulta de tipos institucionales](../dbt/analyses/dbeaver/11_tipos_institucionales_ti.sql) reúne **tipo institucional, producto, mes y territorio** en una vista conjunta de orden por producto. Se compara con los agregados del [informe inicial](demanda_ti_2025.md). La implementación materializa los modelos TI en dbt. La interfaz consulta la base en modo de solo lectura.

### Navegación del resumen al detalle

En la interfaz, un doble clic en un tipo de entidad abre sus organismos. Cada organismo se puede abrir para ver sus unidades compradoras y, desde ellas, las órdenes y sus productos. Se conservan los filtros activos de período, rubro o producto, región y comuna. Por ejemplo, desde **Universidades estatales**, con **portátiles** y **Biobío** seleccionados, se mostrarán solo las compras que explican ese subtotal.

El detalle debe indicar el nivel actual y permitir regresar al resumen con los mismos filtros. Cada nivel conserva el código necesario para verificar el siguiente. El monto de la selección proviene de las líneas TI correspondientes y el conteo se recalcula por orden única. El flujo se puede reproducir con las consultas disponibles del [análisis por tipo](demanda_ti_por_tipo_2025.md#reproducir-y-abrir-el-detalle). El doble clic y los botones de navegación están disponibles en el dashboard, usando la base local.

## Orden de trabajo y criterios de aceptación

1. **Construir la clasificación institucional de 2025.** Partir de los organismos observados, revisar el grupo combinado de Gobierno Central y universidades con fuentes institucionales y registrar tipo, vigencia y evidencia. Mantener sector de origen y casos ambiguos para que el total nacional se preserve.
2. **Integrar la clasificación con el detalle de orden y producto.** Verificar claves y uniones para que cada producto tenga una fila de catálogo, cada orden una ubicación y cada organismo un tipo principal en 2025. Comparar cantidades de filas, órdenes distintas y monto antes y después de agregar atributos.
3. **Publicar las cinco lecturas en el mismo corte.** Tipo institucional, producto, monto, evolución mensual y territorio deben poder filtrarse juntos. Mostrar en cada salida el período, la cobertura monetaria y comunal, el alcance TI y la referencia al detalle.
4. **Verificar comparaciones entre tipos.** Para un mismo producto, comparar universidades y municipalidades en una región y reconstruir las órdenes, el monto y las entidades activas de cada mes. Verificar que los organismos multirregionales se cuenten una sola vez en el total nacional de su tipo. Revisar una orden con varios productos TI y otra con líneas TI y ajenas al alcance.
5. **Cerrar la conciliación del MVP.** En el corte local original, la vista general debe recuperar 68.131 órdenes, 1.116 organismos, 62.413 órdenes con neto y 54.199 con comuna. La suma de los meses debe recuperar el total anual. Los conteos únicos por producto o tipo bajo otros filtros se recalculan a partir del detalle. Los cambios en versiones de las fuentes deben quedar identificados antes de interpretar diferencias.

### Cómo reproducir el diagnóstico del sector

Usar la [generación del corte actual](demanda_ti_2025.md#método-y-reproducción) y el archivo local `data/raw/chilecompra/referencias/2026-12-12/Instituciones_compradoras.zip`. Del CSV interno se leen `Codigo Institución` y `Sector`, eliminando espacios de los extremos y omitiendo valores vacíos. Se agrupan los valores distintos de sector por código antes de cruzar con `compradores_ti.parquet`, que ya tiene una fila por organismo. Para el diagnóstico, un sector distinto conserva la etiqueta y más de uno se marca como ambiguo. Dentro de cada grupo se cuentan organismos y se suman sus órdenes. Se contrastó el resultado mediante una agrupación independiente en DuckDB y se verificó la reconciliación nacional.
