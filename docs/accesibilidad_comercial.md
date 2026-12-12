# Accesibilidad comercial en Compra Ágil · diagnóstico de factibilidad

> Este diagnóstico mensual precede al [piloto anual de 2025](piloto_accesibilidad_2025.md). Las definiciones aplicadas al año completo figuran en el [método anual](metodo_accesibilidad_2025.md).

**Decisión recomendada.** Avanzar primero con la intensidad de participación en solicitudes con respuestas. Mantener en validación las tasas de selección y posponer los indicadores de oportunidades sin respuesta, éxito por tamaño y entrada de proveedores. La evidencia corresponde a mayo de 2025, Chile completo, con seguimiento de órdenes hasta el 30 de junio. No se extrapola al año.

**Hallazgo.** La mitad central de las solicitudes observadas reúne entre 5 y 13 proveedores en tóner y entre 2 y 6 en catering. Un vendedor de catering podría investigar los requerimientos con poca participación para entender sus exigencias logísticas. Menos respuestas también podrían acompañar requisitos especializados, costos altos o cobertura geográfica limitada. Las órdenes por sí solas no permiten distinguir estas explicaciones.

## 1. Fuentes y alcance comprobado

Corte de consulta del 12 de diciembre de 2026. El [inventario de fuentes](data_sources.md) conserva las condiciones generales, formatos y rutas. Aquí se registran las pruebas específicas de [Compra Ágil](https://datos-abiertos.chilecompra.cl/descargas/compra-agil).

| Fuente | Verificación | Implicación |
|---|---|---|
| Cotizaciones COT, ZIP público mensual según publicación de la solicitud | Los 12 archivos de 2025 respondieron HTTP 200 a HEAD. También mayo de 2020 y enero de 2021, 2022, 2023 y 2024. Se leyó la cabecera del primer CSV de cada mes de 2025. Solo mayo se leyó íntegramente. | El publicador describe respuestas de proveedores y publicación mensual al mes siguiente. Una cabecera accesible no acredita integridad del mes ni una serie histórica continua. |
| [OC y licitaciones con ofertas](https://datos-abiertos.chilecompra.cl/descargas/ordenes-y-licitaciones) | Descargas masivas públicas mensuales, desde 2007 según el portal, actualizadas diariamente. Parquet locales de OC de mayo y junio y licitaciones de mayo, 79 y 110 columnas respectivamente. | Las OC permiten contrastar resultados posteriores. Las licitaciones contienen ofertas de otro procedimiento. No se concatenan con COT. |
| [API Compra Ágil v2, guía 3.0](https://www.chilecompra.gob.cl/wp-content/uploads/2026/05/Documentacion_API_Compra_Agil.pdf) | Guía leída. GET de listado para el 12 de mayo de 2025 y GET de detalle de una solicitud de tóner devolvieron 403 con ticket. Detalle sin ticket devolvió 401. | El motivo de la denegación no quedó determinado. No se verificó la cobertura histórica ni se recibió información de procesos por esta vía. |
| [OCDS](https://datos-abiertos.chilecompra.cl/descargas/procesos-ocds) | El [ZIP de mayo](https://ocds.blob.core.windows.net/ocds/202505.zip) devolvió 404. El [7z por año](https://ocds-lic-files.da.mercadopublico.cl/2025/202505.7z) devolvió 200 a HEAD, 31.960.163 bytes y firma 7z en lectura parcial. | El portal describe registros mensuales y actualización diaria de los últimos tres años contando el actual. Se comprobó acceso a JSON individual sin registro. No se verificó un universo completo de Compra Ágil en OCDS. |
| [Maestras de Convenio Marco](https://transparenciachc.blob.core.windows.net/maestrascm/CM_publicados.csv) | Índice accesible sin credenciales y prueba de correspondencia con una maestra oficial. | La fecha de la maestra limita la atribución histórica. |

La ficha de COT conserva una referencia a 30 UTM. [ChileCompra documentó el cambio a 100 UTM desde el 12 de diciembre de 2024](https://www.chilecompra.cl/2024/12/atencion-compradores-gestiona-todas-tus-compras-agiles-antes-del-10-de-diciembre/), con primer llamado a empresas de menor tamaño y posibilidad de ampliar la convocatoria. No se aplicó el límite antiguo ni se dedujo la elegibilidad de una empresa a partir de su mera presencia. Comparar tipos de proveedor exige observar a qué llamados podían concurrir.

### Fuentes complementarias

**API.** Según las secciones 4 a 6 de la guía, el listado en `https://api2.mercadopublico.cl/v2/compra-agil` admite filtros de publicación y cambios, estado, región y paginación de hasta 50 resultados. No dispone de filtro directo por código de organismo. El detalle añade `/{codigo}`. Se documentan primer y segundo cierre, productos solicitados, `id_cotizacion`, `codigo_empresa`, `es_emt`, `activo`, cotizaciones por producto, cantidad y precio unitario. Varios campos de selección están señalados como no confirmados por la propia guía. La vista de proveedores corresponde al llamado vigente. Un arreglo vacío no basta para declarar cero ofertas en todos los llamados.

Los estados documentados incluyen publicada, cerrada, desierta, cancelada y proveedor seleccionado. El último puede incluir OC emitida. La guía recomienda comprobar `orden_compra.id_orden_compra` y describe `id_oc`, aunque el código externo puede venir vacío. No se validó la equivalencia con `ID` de OC masivas. Las fechas de última modificación y de creación de cotización no identifican la fecha de selección.

**Uso responsable.** [Políticas de la API](https://www.chilecompra.gob.cl/api/). Ticket personal en cabecera HTTPS para v2. Respetar el límite comunicado de 10.000 consultas diarias y cualquier cuota más restrictiva del servicio. Ante 429 detener consultas hasta el día siguiente. Para alta demanda el publicador aconseja 22:00–07:00. Aclarar los 403 mediante el [centro de ayuda](https://ayuda.mercadopublico.cl/) antes de planificar una extracción. El diagnóstico local no lee credenciales. Se atribuyen las fuentes y se publican únicamente agregados. No se extiende la licencia de un JSON a los ZIP.

**Licitaciones.** En mayo se verificaron 174.842 filas y 8.725 códigos externos. Hay 1.683 filas de tóner en 52 códigos y 379 de catering en 47. Se incluyen los tipos presentes en el archivo, entre ellos CO en catering. Una futura comparación de licitaciones públicas deberá filtrar tipos documentados. Se observaron 1.295 y 173 filas de oferta aceptada pero no seleccionada, respectivamente. `Estado Oferta` y `Oferta seleccionada` miden aspectos distintos. La relación candidata es `CodigoExterno → Codigoitem → CodigoProveedor`, con `Cantidad Ofertada`, `MontoUnitarioOferta`, `Moneda de la Oferta`, `FechaEnvioOferta`, `CantidadAdjudicada` y `MontoLineaAdjudica`. Falta validar versiones y unicidad. Los diccionarios v1 de [licitaciones](https://www.chilecompra.gob.cl/wp-content/uploads/2026/03/Documentacion-API-Mercado-Publico-Licitaciones.pdf) y [OC](https://www.chilecompra.gob.cl/wp-content/uploads/2026/03/Documentacion-API-Mercado-Publico-oc.pdf) respondieron 200 y describen las APIs. No se verificó un diccionario versionado del ZIP COT ni equivalencia completa de los CSV con las APIs.

**OCDS.** El [listado de mayo](https://api.mercadopublico.cl/APISOCDS/OCDS/ListaOCDSAgnoMes/2025/05/1/1) informó 9.666 registros en su paginación. En el caso 1614-10-LP25 se leyeron cuatro publicaciones de [tender](https://api.mercadopublico.cl/APISOCDS/OCDS/tender/1614-10-LP25) y una de [award](https://api.mercadopublico.cl/APISOCDS/OCDS/award/1614-10-LP25) con estado `unsuccessful`. Los paquetes declararon CC0 y versión 1.2. Agrupar por `ocid` y ordenar versiones por fecha e ID antes de contar procesos. La existencia de una etapa award no garantiza una adjudicación exitosa. El listado y el Parquet de ofertas tienen universos pendientes de conciliar. Su diferencia de recuentos no demuestra omisiones.

## 2. Qué representa una fila

El [ZIP de mayo](https://transparenciachc.blob.core.windows.net/trnspchc/COT_2025-05.zip) contiene dos CSV separados por punto y coma. Se procesaron ambos sin expandirlos a disco. Las 1.159.956 filas tienen 30 campos y fecha de publicación de mayo. Se observan 71.934 códigos de solicitud. Se recuperaron todas las filas de las 2.215 solicitudes con alguno de los dos códigos exactos para comprobar si también contenían otros productos.

**Cambio de esquema.** Las primeras cabeceras de enero a septiembre coinciden con las de mayo. De octubre a diciembre se observaron 34 campos. Se agregan `NombreOOPP`, `FechaAceptacionOCProveedor`, `ConsideraRequisitosMedioambientales` y `ConsideraRequisitosImpactoSocialEconomico`. Leer por nombre y registrar versión mensual. Aceptar una OC y seleccionar una cotización son eventos diferentes.

| Entidad | Clave y cardinalidad observada | Precaución |
|---|---|---|
| Solicitud | `CodigoCotizacion` identifica un conjunto con una unidad, fecha de publicación, cierre y estado consistentes en la muestra. | Falta separar llamados y cambios de estado. |
| Producto solicitado | Una solicitud admite varios `CodigoProducto` y varias filas para el mismo código. | Sin ID de ítem inequívoco en COT de mayo. Un solo código puede agrupar especificaciones distintas. |
| Participante | Par solicitud y RUT normalizado con dígito verificador válido. Una empresa puede aparecer muchas veces. | No hay ID de oferta o llamado en el CSV de mayo. No se deduplican versiones por precio. |
| Selección | `ProveedorSeleccionado` en filas del participante, con valores si/no. | Se comprueba consistencia antes de etiquetar. Una ausencia de «si» no demuestra rechazo. |
| Solicitud y orden | Puente de pares distintos `CodigoCotizacion, CodigoOC`. Hay de cero a varias OC. Una OC citada no aparece en dos solicitudes del mismo producto en la muestra. | Cruzar por `CodigoOC = Codigo` de OC tipo AG, verificar proveedor, unidad y presencia del producto. Nunca unir cada oferta directamente con todas las líneas para sumar montos. |
| Comprador | `CodigoUnidaddeCompra` frente a `CodigoUnidadCompra` de OC. El organismo en OC se identifica por `CodigoOrganismoPublico`. | Una unidad no equivale a un organismo. Inferir organismo únicamente desde OC excluiría solicitudes sin orden. |

Para proteger identidades, el script valida y cruza RUT en memoria con `RutSucursal`, sin imprimirlos ni producir tablas personales. No se encontró un RUT de sucursal vinculado a varios códigos de proveedor entre los enlaces de cada producto. Esto no certifica una identidad estable entre años. Si se requiere persistencia, proponer HMAC-SHA256 con secreto local exclusivo, separado del ticket, y almacenar solo el alias. No publicar microdatos ni usar un hash simple de RUT.

## 3. Evidencia de mayo

| Medida | Tóner 44103103 | Catering 90101603 |
|---|---:|---:|
| Filas del producto | 21.468 | 8.363 |
| Solicitudes con respuestas observadas | 836 | 1.379 |
| Unidades compradoras | 479 | 531 |
| Participantes distintos en el mes | 541 | 1.103 |
| Pares solicitud–participante | 8.049 | 6.507 |
| Participantes por solicitud, mínimo / P25 / mediana / P75 / máximo | 1 / 5 / 9 / 13 / 37 | 1 / 2 / 4 / 6 / 26 |
| Solicitudes con un participante | 34 (4,07 %) | 213 (15,45 %) |
| Solicitudes con varios códigos de producto | 254 | 66 |
| Solicitudes que repiten algún par proveedor–producto | 553 | 344 |
| Estado OC Emitida / Cerrada / Cancelada / Desierta | 613 / 148 / 74 / 1 | 1.125 / 151 / 103 / 0 |
| Sin una marca positiva de selección | 223 | 254 |
| Con un participante marcado «si» al menos una vez | 613 | 1.125 |
| Con más de un participante marcado «si» | 0 | 0 |
| Con «si» y «no» para un mismo participante | 33 | 56 |
| Participantes con alguna marca positiva / en más de una solicitud | 130 / 60 | 541 / 213 |
| Solicitudes con alguna OC / con varias OC | 614 / 13 | 1.130 / 12 |
| Códigos distintos de OC citados | 627 | 1.143 |
| OC encontradas en AG de mayo–junio | 578 | 1.099 |
| Coinciden también RUT seleccionado y código de producto | 578 | 1.099 |
| Coincide además la unidad compradora | 551 | 1.065 |
| Solicitudes con selección coherente, una sola OC y los tres controles | 513 | 1.001 |
| De estas, con OC aceptada o recepción conforme | 513 | 990 |
| De las 513 y 1.001, con un solo código solicitado | 362 | 962 |

Los resultados de intensidad son por solicitud que contiene el código. En todos los casos el conjunto de participantes de las filas del producto coincide con el de la solicitud completa. Es compatible con una expansión de productos por participantes. Por eso, la aparición junto al código no demuestra que se ofertara esa línea particular. La mediana y los cuartiles inclusivos dan el centro y la dispersión sin dejar que unos pocos procesos con muchos participantes dominen el resultado.

**Resultados pendientes.** Hay 14.736 y 5.585 filas marcadas «no» que igualmente traen una OC. Una y cinco solicitudes, respectivamente, tienen código de OC sin marca positiva. Las 49 y 44 referencias no encontradas en la ventana permanecen sin resolver. No se identificaron adjudicatarios múltiples con la marca disponible. La combinación de varias órdenes y marcas contradictorias exige recuperar llamados, reemplazos y versiones antes de concluir que hay un único resultado definitivo. La solicitud desierta de tóner tiene una respuesta registrada, evidencia directa de que desierta y cero respuestas son categorías distintas.

**Tiempo.** Se usaron días calendario. Desde publicación hasta cierre la mediana fue dos días en ambos productos, con rangos de 1–17 y 1–14. Desde cierre hasta envío de OC enlazada las medianas fueron tres y dos días, con rangos de 0–33 y 0–24. Se encontraron 31 y 18 envíos en junio. La primera distribución pondera solicitudes y la segunda órdenes enlazadas. El archivo COT no contiene una fecha de selección ni de emisión precisa. `FechaEnvio` no las sustituye. Se desconoce la evolución posterior de las solicitudes cerradas. En el piloto anual se debe seguir la cohorte de diciembre en 2026 y medir casos pendientes al corte.

**Precio y tamaño empresarial.** Los 29.831 registros objetivo tienen RUT válido, etiqueta MiPyme, CLP y `MontoTotal` interpretable y positivo. Esta uniformidad impide contrastar tamaños. El campo es un total y carece de precio unitario explícito. En 219 de 254 solicitudes multiproducto de tóner y 63 de 66 de catering cada participante repite la misma combinación de moneda, total y selección entre filas. En 124 y 92 solicitudes hay al menos un participante con distintos totales publicados. Sumar filas inflaría importes y elegir el menor descartaría posibles versiones.

Como prueba de estructura, se exigió un solo código, una fila por participante, dos o más participantes, cantidad solicitada común positiva, totales CLP positivos, un seleccionado y una OC citada. Quedaron 135 y 698 solicitudes. La mediana de (máximo − mínimo) / mediana de los totales dentro de cada solicitud fue 1,226 y 0,380. Es una dispersión preliminar de totales de un subconjunto condicionado a selección. Faltan cantidad efectivamente ofrecida, impuestos, unidad, flete, especificación y admisibilidad para comparar precios o recomendar descuentos. No se presupone que el menor precio gana.

## 4. Matriz de factibilidad para el piloto

Una **participación** cuenta una vez a cada proveedor dentro de la solicitud. Al recuperar llamados, se debe elegir explícitamente entre proceso completo y llamado, sin sumar personas repetidas. Un **resultado resuelto** exige desenlace verificable, selección coherente o constancia de término sin selección. Las cancelaciones, pendientes, marcas conflictivas y faltantes se informan aparte. Los denominadores deben mostrarse junto a cada tasa.

| Indicador y viabilidad | Unidad, población y fórmula | Requisito y límite | Decisión comercial |
|---|---|---|---|
| Oportunidades publicadas · pendiente | Por producto y mes, contar solicitudes únicas publicadas con ese producto entre todas las publicaciones del período. Conteo sin divisor. | Padrón completo de publicaciones, incluidas las sin respuesta. COT solo respalda solicitudes observadas con respuesta. | Dimensionar el flujo de oportunidades que se debe monitorear. |
| Oferentes distintos · viable con alcance limitado | Por solicitud con respuesta, contar RUT válidos distintos de la solicitud. | Distinguir participantes registrados de ofertas válidas o específicas de una línea. | Estimar cuántos competidores suelen presentarse. |
| Intensidad · viable con alcance limitado | Una observación por solicitud respondida. Distribución de n participantes y proporción para cada n = solicitudes con n / solicitudes observadas. | Desglosar por producto, período, región y llamado cuando estén disponibles. Una solicitud pesa uno. | Distinguir procesos concurridos y mercados locales. |
| Cero ofertas · pendiente | Solicitudes cerradas con cero respuestas verificadas en todos los llamados / cerradas con historial completo. | Padrón y conteo explícito. Una fila ausente, una desierta o una lista vacía del último llamado no bastan. | Investigar demanda sin atender. |
| Oferente único · condicional | Solicitudes con un RUT / solicitudes con respuesta del corte. Para tasa sobre todas las cerradas se requiere otro denominador. | El único participante puede no ser admisible. | Revisar especificaciones y barreras logísticas. |
| Selección y término sin selección · condicional | Solicitudes con selección confirmada / solicitudes resueltas. Para término sin selección usar el numerador complementario en la misma base. | Validar estados finales, llamados y conflictos. No incluir canceladas como derrotas. | Evaluar la frecuencia de desenlaces comerciales. |
| Adjudicación formal · pendiente para AG | Procesos con acto de adjudicación vigente / procesos formalmente resueltos del mecanismo que corresponda. Para AG medir aparte solicitudes seleccionadas con OC verificada / seleccionadas con seguimiento completo. | Se requiere el acto o resultado formal. Una marca, una OC y un pago son eventos diferentes. | Entender la transición de selección a orden. |
| Éxito histórico por proveedor y producto · condicional | Pares proveedor–proceso con selección de ese producto / pares del mismo proveedor con participación válida y desenlace conocido en ese producto. | Verificar oferta de línea o restringir a un código. Mostrar numerador, soporte, exclusiones y cobertura. | Revisar el desempeño observado en un nicho, sin pronosticar. |
| Entrada y éxito de nuevos participantes · pendiente | Por ventana previa completa, proveedores sin participación anterior observada / participantes con historia verificable. Éxito = participaciones seleccionadas de esa cohorte / participaciones resueltas de esa cohorte. | Distinguir nuevo en producto, mecanismo o plataforma. Acordar ventana y probar sensibilidad. Primera aparición en 2025 no acredita entrada. | Evaluar precedentes de incorporación. |
| Dispersión de precios · exploratoria | Por ítem comparable con varias cotizaciones válidas, calcular (P75 − P25) / mediana positiva de precios unitarios. Resumir entre ítems con igual peso. | Requiere cantidades, unidad, moneda, condiciones e identificación de oferta vigente. La prueba con totales es solo diagnóstica. | Investigar variación de precios y costos. |
| Recurrencia · condicional | Por proveedor, contar procesos distintos con selección y meses activos. Fracción recurrente = seleccionados en más de un proceso / seleccionados distintos. | Depurar versiones y distinguir contratos repetidos del mismo comprador. | Explorar continuidad de relaciones comerciales. |
| Concentración de participantes y seleccionados · condicional | En procesos comparables de resultado conocido, cuota por actor = sus pares / total de pares de participación o selección, respectivamente. HHI = 10.000 × suma de cuotas al cuadrado en cada base. | Denominadores positivos, identidades completas y misma cohorte. Separar concentración de frecuencia y de ventas. | Determinar si el resultado se concentra más que la participación. |
| Diferencias entre organismos · condicional | Por organismo y producto, mediana de participantes y solicitudes con selección / resueltas de ese organismo. | Construir puente unidad–organismo con vigencia independiente de ganar. Comparar mezcla de cantidades, regiones y llamados. | Priorizar compradores para revisar sus requisitos. |

## 5. Convenio Marco

Se comprobaron 60.450 líneas CM con código ONU cero en mayo, repartidas en 16 convenios. En las 60.450, las especificaciones de comprador y proveedor empezaban con el mismo identificador numérico entre paréntesis. Se extrajo únicamente ese identificador mediante `^\((\d+)\)`. No se compararon nombres.

En la [maestra 2239-19-LR23](https://transparenciachc.blob.core.windows.net/maestrascm/MaestraProd_cm_2239-19-lr23.zip) se agruparon filas por número de licitación e ID de producto. Había 12 claves, todas con un solo código ONU. De 41 líneas del convenio, 41 coincidieron en convenio e ID, código ONU reconocido por el catálogo y RUT de proveedor dentro de la clave. Usar `IDItem` como ID de producto produjo cero coincidencias. Un cruce directo sin consolidar región y proveedor podría multiplicar filas.

La maestra de software e infraestructura corresponde al 4 de diciembre de 2026. La prueba respalda una vía de recuperación, sin establecer vigencia en mayo de 2025 ni cobertura de las dos categorías objetivo. El siguiente paso sería validar versiones históricas, convenios retirados, claves ambiguas y consistencia con líneas originalmente codificadas. Mantener el dato original y una eventual clasificación recuperada por separado. No se modificó el piloto monetario.

## 6. Decisiones antes de ampliar

1. **Unidad.** Empezar por solicitudes respondidas con un solo código para análisis de producto y presentar todas las que lo contienen como sensibilidad. La restricción cambia especialmente la muestra de tóner.
2. **Desenlace.** Conservar dos capas descriptivas, selección publicada coherente y enlace estricto a OC. La segunda sirve para validar trazabilidad. Usarla como único denominador de éxito eliminaría procesos sin conversión y sesgaría la tasa.
3. **Cobertura.** Resolver el acceso a la API y contrastar un día completo de publicaciones y ambos llamados frente al COT. Priorizar casos cerrados, contradictorios, con varias OC y sin coincidencia. Si no se recupera el padrón, mantener la denominación «solicitudes con respuestas observadas».
4. **Proveedor.** Acordar si interesa entrada al producto o entrada al mecanismo, y qué período previo justifica esa pregunta comercial. Hasta entonces limitar comparaciones a participación y recurrencia observadas. Validar la etiqueta MiPyme en otros meses antes de interpretar diferencias por tamaño.

## 7. Reproducción

Desde la raíz, con el entorno existente, ejecutar:

~~~bash
.venv/bin/python -m chile_procurement.analysis.diagnostico_accesibilidad
~~~

El [script](../src/chile_procurement/analysis/diagnostico_accesibilidad.py) no requiere red, ticket ni dependencias nuevas. Lee las fuentes crudas por streaming y usa SQLite en memoria para contrastar recuentos, participantes únicos por solicitud, selección y enlaces estrictos. Se contrastaron también los recuentos principales con una lectura independiente por nombres de columna usando los identificadores publicados antes de normalizar. La salida esperada termina en «Controles SQL correctos».

| Entrada relativa a data/raw/chilecompra/ | Versión |
|---|---|
| cotizaciones_compra_agil/COT_2025-05.zip | SHA-256 `1469e65b8e98899f3e66ceea559f3f5b6f455c60a5511af2f2e7a54c87f91765` |
| referencias/2026-12-12/MaestraProd_cm_2239-19-lr23.zip | SHA-256 `096a94ce918f5e4f5cca12af2360f055a11bc132746f67879ab98f7a11fceba7` |
| referencias/2026-12-12/Listado_rubros_ONU.xlsx | [Versión del piloto](metodo_segmentacion_2025.md) |
| ordenes_de_compra/2025-05.parquet y 2025-06.parquet | ETag del ZIP de origen `0x8DF14C92CC77ED3` y `0x8DF14C8CCFF8B52` |
| licitaciones/2025-05.parquet | ETag `0x8DE9B61AAEC5088` |

Las comprobaciones HTTP son observaciones de acceso del corte, separadas del cálculo local. Para repetirlas sin descargar la serie, aplicar HEAD a `https://transparenciachc.blob.core.windows.net/trnspchc/COT_2025-MM.zip` con mes de dos dígitos, solicitar el inicio con Range (4096 bytes bastaron para febrero–abril y junio–diciembre) y descomprimir solo el inicio del primer miembro para comparar la cabecera. La fecha de consulta del ZIP no garantiza que cada estado refleje esa fecha. Los archivos originales contienen información personal y deben quedar fuera de Git.
