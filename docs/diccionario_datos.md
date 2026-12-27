# Diccionario de datos

Generado por `python -m chile_procurement.warehouse.diccionario` desde `dbt/target/manifest.json`. No se edita a mano: las descripciones se mantienen en los YAML de `dbt/models/`. Véase [la capa analítica](capa_analitica.md).

## Esquema `staging`

| Modelo | Materialización | Descripción | Depende de |
|---|---|---|---|
| `stg_accesibilidad__cohortes` | view | Solicitud × producto de interés con resultado y neto vinculado del piloto. | cohortes |
| `stg_accesibilidad__enlaces` | view | Comprobaciones solicitud × producto × OC referenciada. | enlaces |
| `stg_accesibilidad__ordenes` | view | OC usadas por el piloto de accesibilidad, con su alias de proveedor. | ordenes |
| `stg_accesibilidad__organismo` | view | Demanda AG anual por producto y organismo calculada por el piloto Python. | organismo |
| `stg_accesibilidad__participaciones` | view | Pares solicitud × proveedor (alias HMAC del RUT). | participaciones |
| `stg_accesibilidad__solicitudes` | view | Solicitudes de Compra Ágil del piloto, con organismo y región del directorio oficial. | solicitudes |
| `stg_chilecompra__oc_lineas` | view | Una fila por línea de OC del año, con nombres en español, montos convertidos a DECIMAL(38,13) y proveedores seudonimizados (proveedor_key y proveedor_rut_alias). No expone código, RUT ni nombre del proveedor. | ordenes_de_compra, proveedores_oc |
| `stg_referencias__catalogo_clase` | view | Jerarquía del catálogo por clase. rutas > 1 indica etiquetas ambiguas. | catalogo_clase |
| `stg_referencias__catalogo_producto` | view | Catálogo ONU de ChileCompra por código de producto (versión con SHA-256 verificado). | catalogo_producto |
| `stg_referencias__oc_excluidas` | view | Valores de las listas oficiales de OC erróneas y diferencias de moneda. | oc_excluidas |

### `staging.stg_accesibilidad__ordenes`

Pruebas: `alias_consistentes_entre_pipelines`

### `staging.stg_accesibilidad__solicitudes`

Pruebas: `not_null(solicitud)`, `unique(solicitud)`

### `staging.stg_chilecompra__oc_lineas`

| Columna | Descripción |
|---|---|
| `neto_linea` | totalLineaNeto convertido con decimal_publicado() (equivalente a number() del piloto). |
| `proveedor_key` | Alias HMAC-SHA256 del código de proveedor normalizado. |
| `proveedor_rut_alias` | Alias HMAC-SHA256 del RUT de la sucursal (mismo alias del piloto de accesibilidad). |

Pruebas: `lineas_conservadas`

### `staging.stg_referencias__catalogo_producto`

Pruebas: `not_null(producto)`, `unique(producto)`

## Esquema `intermediate`

| Modelo | Materialización | Descripción | Depende de |
|---|---|---|---|
| `int_metricas__clase_anual` | table |  | fct_oc_clase |
| `int_metricas__clase_canal` | table |  | fct_oc_clase |
| `int_metricas__clase_mes` | table |  | fct_oc_clase |
| `int_metricas__clase_region` | table |  | fct_oc_clase |
| `int_metricas__producto_anual` | table |  | fct_oc_producto |
| `int_metricas__producto_canal` | table |  | fct_oc_producto |
| `int_metricas__producto_mes` | table |  | fct_oc_producto |
| `int_metricas__producto_region` | table |  | fct_oc_producto |
| `int_oc__cabeceras` | table | Una fila por OC con los controles de consistencia y la única implementación de la población de actividad y de la cascada monetaria (reason() del piloto de segmentación). | int_oc__lineas, region_etiquetas, stg_referencias__oc_excluidas |
| `int_oc__lineas` | view | Líneas de OC con la clase del catálogo. Vista por defecto (ver var materializacion_lineas). | stg_chilecompra__oc_lineas, stg_referencias__catalogo_producto |

### `intermediate.int_oc__cabeceras`

| Columna | Descripción |
|---|---|
| `variantes_cabecera` | Debe ser 1. Más de una variante indica cabeceras contradictorias entre líneas. |
| `archivos` | Debe ser 1. Una OC no puede aparecer en dos archivos mensuales. |
| `lineas_categoria_discordante` | Líneas cuya categoría publicada no coincide con la clase del catálogo. Debe ser 0 en la población de actividad. |
| `fecha_envio` | Fecha de envío. Su mes debe coincidir con el archivo mensual. |

Pruebas: `accepted_values(archivos)`, `accepted_values(items_vacios)`, `accepted_values(lineas_categoria_discordante)`, `accepted_values(variantes_cabecera)`, `items_unicos_y_mes_coherente`, `not_null(fecha_envio)`, `not_null(orden)`, `not_null(region_codigo)`, `unique(orden)`

### `intermediate.int_oc__lineas`

Pruebas: `lineas_conservadas`, `neto_cierra_entre_granos`, `unidad_un_organismo`

## Esquema `core`

| Modelo | Materialización | Descripción | Depende de |
|---|---|---|---|
| `brg_cot_solicitud_oc` | table | Puente solicitud × producto × OC referenciada, con los controles estrictos del piloto. | fct_oc, stg_accesibilidad__enlaces |
| `brg_proveedor_rut` | table | Puente muchos a muchos entre el alias del código de proveedor y el alias del RUT. | proveedores_oc |
| `dim_clase` | table | Clases del catálogo ONU de ChileCompra más SIN_CLASIFICAR. | stg_referencias__catalogo_clase |
| `dim_mecanismo` | table | Mecanismos de compra. | mecanismos |
| `dim_mes` | table | Dimensión de fecha mensual. Cumple los roles de mes de envío (OC) y mes de publicación (cotizaciones). |  |
| `dim_organismo` | table | Organismos compradores de OC y del directorio de cotizaciones. | int_oc__lineas, stg_accesibilidad__solicitudes |
| `dim_producto` | table | Productos del catálogo más los códigos observados fuera de él (0, Convenio Marco sin clasificar). | int_oc__lineas, stg_referencias__catalogo_producto |
| `dim_proveedor` | table | Proveedores de OC seudonimizados. No contiene código, RUT ni nombre. | proveedores_oc |
| `dim_region` | table | Regiones de Chile con código CUT. | regiones |
| `dim_unidad_compra` | table | Unidades de compra con su organismo. La región no se guarda aquí porque cambia entre OC. | int_oc__lineas, region_etiquetas, stg_accesibilidad__solicitudes |
| `fct_cot_participacion` | table | Hecho de participación. Grano solicitud × proveedor (alias HMAC del RUT). Cada proveedor cuenta una vez por solicitud. | stg_accesibilidad__participaciones |
| `fct_cot_solicitud_producto` | table | Hecho de Compra Ágil. Grano: solicitud × producto de interés (tóner 44103103 y catering 90101603). Integra el piloto anual de accesibilidad. Población de participación: completa = identificación completa y al menos un participante. Población de selección: seleccion = 'coherente'. Población de vinculación: confirmada (OC única verificada), activa y neto_vinculado. | region_etiquetas, stg_accesibilidad__cohortes, stg_accesibilidad__solicitudes |
| `fct_oc` | view | Hecho de órdenes de compra. Grano: una OC enviada en el año analizado (todas las poblaciones). Vista sobre int_oc__cabeceras. Población de actividad: estados Aceptada y Recepcion Conforme. Población monetaria: actividad y motivo 'incluida'. | int_oc__cabeceras |
| `fct_oc_clase` | table | Hecho OC × clase. Resuelve la relación muchos a muchos entre órdenes y clases y es la unidad analítica validada en el piloto. Las líneas sin clase forman la clase SIN_CLASIFICAR. Contar órdenes del mercado exige un recuento distinto: una OC puede aparecer en varias clases. | int_oc__cabeceras, int_oc__lineas |
| `fct_oc_producto` | table | Hecho OC × código de producto, con la misma lógica que fct_oc_clase. | int_oc__cabeceras, int_oc__lineas |

### `core.brg_cot_solicitud_oc`

Pruebas: `combinacion_unica`

### `core.brg_proveedor_rut`

Pruebas: `combinacion_unica`

### `core.dim_clase`

Pruebas: `not_null(clase)`, `relationships(clase)`, `unique(clase)`

### `core.dim_mecanismo`

Pruebas: `not_null(canal)`, `relationships(canal)`, `unique(canal)`

### `core.dim_mes`

Pruebas: `not_null(periodo)`, `relationships(periodo)`, `unique(periodo)`

### `core.dim_organismo`

Pruebas: `not_null(organismo)`, `relationships(organismo)`, `unique(organismo)`

### `core.dim_producto`

Pruebas: `not_null(producto)`, `relationships(clase)`, `relationships(producto)`, `unique(producto)`

### `core.dim_proveedor`

Pruebas: `not_null(proveedor_key)`, `relationships(proveedor_key)`, `unique(proveedor_key)`

### `core.dim_region`

Pruebas: `not_null(region_codigo)`, `relationships(region_codigo)`, `unique(region_codigo)`

### `core.dim_unidad_compra`

Pruebas: `not_null(unidad)`, `relationships(organismo)`, `relationships(unidad)`, `unique(unidad)`

### `core.fct_cot_participacion`

Pruebas: `combinacion_unica`, `relationships(solicitud)`

### `core.fct_cot_solicitud_producto`

| Columna | Descripción |
|---|---|
| `periodo` | Mes de publicación (AAAA-MM). Rol «mes de publicación» de dim_mes. |
| `organismo` | Código de institución del directorio oficial. NULL si la unidad no figura en el directorio. |
| `region_codigo` | Región de la unidad según el directorio (versión posterior a 2025). |
| `neto_vinculado` | Neto de las líneas del producto en la OC confirmada y activa. No se suma con la demanda AG anual. |

Pruebas: `accepted_values(poblacion)`, `combinacion_unica`, `relationships(organismo)`, `relationships(periodo)`, `relationships(producto)`, `relationships(region_codigo)`, `relationships(solicitud)`, `relationships(unidad)`

### `core.fct_oc`

| Columna | Descripción |
|---|---|
| `orden` | Código de la OC (Codigo). Clave del grano. |
| `periodo` | Mes de envío (AAAA-MM). Rol «mes de envío» de dim_mes. |
| `en_actividad` | Verdadero si el estado es Aceptada o Recepcion Conforme. |
| `motivo` | Primer motivo de la cascada monetaria del piloto. 'incluida' si supera todos los filtros. |
| `es_monetaria` | Actividad y motivo 'incluida'. Solo estas OC aportan neto. |
| `canal` | Mecanismo de compra (CodigoAbreviadoTipoOC, con SE desagregado por procedencia). |
| `organismo` | CodigoOrganismoPublico normalizado. |
| `unidad` | CodigoUnidadCompra normalizado. |
| `region_codigo` | Región de la unidad compradora registrada en la OC (código CUT). No es el lugar de entrega. |
| `proveedor_key` | Alias HMAC del código de proveedor. NULL si la OC no identifica proveedor (peso sin identificar). |
| `proveedor_rut_alias` | Alias HMAC del RUT de la sucursal, igual al usado en el piloto de accesibilidad. |
| `neto_oc` | TotalNetoOC de la cabecera (DECIMAL(38,13)). |
| `neto_monetario` | Suma exacta de totalLineaNeto si la OC es monetaria. NULL en otro caso. |

Pruebas: `accepted_values(motivo)`, `alias_consistentes_entre_pipelines`, `lineas_conservadas`, `neto_cierra_entre_granos`, `not_null(canal)`, `not_null(orden)`, `not_null(region_codigo)`, `relationships(canal)`, `relationships(orden)`, `relationships(organismo)`, `relationships(periodo)`, `relationships(proveedor_key)`, `relationships(region_codigo)`, `relationships(unidad)`, `unique(orden)`

### `core.fct_oc_clase`

| Columna | Descripción |
|---|---|
| `neto_lineas` | Suma de los netos de la clase en la moneda de la OC. NULL si falta un neto o la OC mezcla monedas (Order.native del piloto). |
| `neto_monetario` | neto_lineas cuando la OC completa es monetaria. NULL en otro caso. |
| `discrepancias_qp` | Líneas de OC monetarias con cantidad × precio distinto del neto en más de 1 CLP o con datos faltantes. |

Pruebas: `combinacion_unica`, `lineas_conservadas`, `neto_cierra_entre_granos`, `not_null(clase)`, `not_null(orden)`, `relationships(clase)`, `relationships(orden)`

### `core.fct_oc_producto`

Pruebas: `combinacion_unica`, `conciliacion_lineas_ti`, `lineas_conservadas`, `neto_cierra_entre_granos`, `not_null(producto)`, `relationships(orden)`, `relationships(producto)`

## Esquema `marts`

| Modelo | Materialización | Descripción | Depende de |
|---|---|---|---|
| `clasificacion_ti` | table | Una clasificación por organismo con fuente y evidencia. | compradores_ti, directorio_sectores, tipos_institucionales_2025 |
| `compradores_categoria_ti` | table | Resumen por organismo y clase TI o producto excepcional. | demanda_ti, ordenes_ti |
| `compradores_ti` | table | Resumen nacional de órdenes, actividad mensual y neto por organismo. | demanda_ti |
| `contexto_licitacion_ti` | table | Evidencia semántica de licitaciones vinculadas por código, organismo, unidad y producto, deduplicada independientemente de las ofertas. | detalle_tipo_ti, licitaciones_ti, lineas_ti |
| `demanda_mensual_compradores_ti` | table | Serie mensual por organismo y ubicación. | demanda_ti |
| `demanda_mensual_ti` | table | Serie nacional de órdenes y neto por mes de envío. | demanda_ti |
| `demanda_ti` | table | Orden única con demanda TI y evidencia territorial de 2025. | comunas_cut, dim_organismo, dim_region, fct_oc, licitaciones_ti, ordenes_de_compra, ordenes_ti, region_etiquetas |
| `detalle_lineas_ti` | table | Ítems TI con contexto institucional y naturaleza comercial inferida mediante reglas textuales conservadoras. | contexto_licitacion_ti, detalle_tipo_ti, dim_vendedor_ti, fct_oc, lineas_ti |
| `detalle_tipo_ti` | table | Grano orden por producto TI, con atributos institucionales y territoriales. | clasificacion_ti, demanda_ti, dim_unidad_compra, orden_producto_ti |
| `dim_vendedor_ti` | table | Proveedores TI por alias HMAC, con denominación empresarial publicada cuando es única y presenta una forma societaria reconocible. | detalle_tipo_ti, empresas_ti_verificadas, fct_oc, licitaciones_ti, ordenes_de_compra, proveedores_oc |
| `lineas_ti` | table | Ítems originales de órdenes TI con especificaciones del comprador y proveedor, unidad, moneda e importes publicados. Uso local. | detalle_tipo_ti, fct_oc, fct_oc_producto, ordenes_de_compra |
| `mart_accesibilidad_organismo` | table | Accesibilidad por producto y organismo (población unico) junto a la demanda AG anual de las OC. | dim_organismo, fct_cot_participacion, fct_cot_solicitud_producto, fct_oc_producto |
| `mart_accesibilidad_producto` | table | Intensidad competitiva, selección y vinculación de Compra Ágil por producto, población y corte (anual, mes de publicación, región del directorio). Solo tóner y catering. | fct_cot_participacion, fct_cot_solicitud_producto |
| `mart_cobertura_nacional` | table | Controles nacionales por canal, comparables con cobertura_nacional del piloto. | fct_oc, fct_oc_clase |
| `mart_compradores_clase` | table | Compradores por clase en el año. Regularidad (meses activos y racha de meses consecutivos) y dependencia de proveedores (cuota del principal y HHI interno con su sensibilidad). | dim_organismo, fct_oc_clase |
| `mart_disponibilidad_metricas` | table | Estado de cada familia de métricas por producto. Distingue fuera de alcance, soporte insuficiente, no válido y disponible. | mart_accesibilidad_producto, mart_mercado_producto |
| `mart_exclusiones` | table | Población de actividad por canal, moneda y primer motivo de exclusión. | fct_oc |
| `mart_mercado_clase` | view | Métricas de mercado por clase y corte de una dimensión (corte_tipo = anual, mes, region o canal). Cada fila se recalcula desde las OC del corte. Para combinar filtros, usar metricas_mercado(). | dim_clase, int_metricas__clase_anual, int_metricas__clase_canal, int_metricas__clase_mes, int_metricas__clase_region |
| `mart_mercado_producto` | view | Métricas de mercado por producto y corte de una dimensión. Misma metodología que mart_mercado_clase. | dim_producto, int_metricas__producto_anual, int_metricas__producto_canal, int_metricas__producto_mes, int_metricas__producto_region |
| `mensual_tipo_ti` | table | Doce meses de 2025 por tipo institucional, con neto vacío cuando no existe observación elegible. | clasificacion_ti, demanda_ti, resumen_tipo_ti |
| `orden_producto_ti` | table | Una combinación de orden y producto incluido en TI. | demanda_ti, dim_producto, fct_oc_producto, ordenes_ti |
| `ordenes_ti` | table | Alcance de clases TI y producto excepcional, con unión a órdenes activas. | dim_clase, dim_producto, fct_oc_clase, fct_oc_producto |
| `productos_ti` | table | Indicadores nacionales por código de producto TI. | orden_producto_ti |
| `productos_tipo_ti` | table | Indicadores por tipo institucional y código de producto TI. | detalle_tipo_ti |
| `registro_funciones` | table | Funciones de tabla creadas en la base para recalcular métricas con filtros combinados. | fct_cot_participacion, fct_cot_solicitud_producto, fct_oc_clase, fct_oc_producto |
| `resumen_tipo_ti` | table | Indicadores de demanda por tipo institucional, al grano orden. | clasificacion_ti, demanda_ti |
| `territorial_tipo_ti` | table | Indicadores por región y comuna, con indicador de subtotal regional. | clasificacion_ti, demanda_ti |
| `ubicacion_compradores_ti` | table | Órdenes por organismo, región, comuna y evidencia de ciudad. | demanda_ti |

### `marts.clasificacion_ti`

Pruebas: `not_null(organismo)`, `unique(organismo)`

### `marts.contexto_licitacion_ti`

Pruebas: `combinacion_unica`

### `marts.demanda_ti`

Pruebas: `conciliacion_ti`, `not_null(orden)`, `unique(orden)`

### `marts.detalle_lineas_ti`

| Columna | Descripción |
|---|---|
| `naturaleza` | Modalidad inferida por señales explícitas. Los casos sin señal o con señales incompatibles permanecen visibles. |
| `renovacion` | Indicación de renovación explícita en las fuentes textuales del ítem. |

Pruebas: `accepted_values(naturaleza)`, `combinacion_unica`, `conciliacion_naturaleza_ti`, `not_null(naturaleza)`

### `marts.detalle_tipo_ti`

Pruebas: `combinacion_unica`, `conciliacion_lineas_ti`, `conciliacion_ti`

### `marts.dim_vendedor_ti`

Pruebas: `not_null(proveedor_key)`, `privacidad_vendedor_ti`, `unique(proveedor_key)`

### `marts.lineas_ti`

| Columna | Descripción |
|---|---|
| `neto_elegible` | Neto de la línea en CLP cuando la orden completa cumple los criterios monetarios. |

Pruebas: `combinacion_unica`, `conciliacion_lineas_ti`, `conciliacion_naturaleza_ti`, `not_null(item)`

### `marts.mart_accesibilidad_producto`

| Columna | Descripción |
|---|---|
| `n` | Solicitudes con identificación completa y al menos un participante. |
| `p50` | Mediana de participantes distintos por solicitud. |
| `fraccion_uno` | Solicitudes con un único participante / n. |
| `hhi_participacion` | HHI con cuota = participaciones del proveedor / participaciones del corte. |
| `confirmacion_sobre_coherentes` | Selecciones confirmadas con OC / selecciones coherentes. |

Pruebas: `combinacion_unica`, `denominadores_accesibilidad`

### `marts.mart_cobertura_nacional`

Pruebas: `neto_cierra_entre_granos`, `not_null(canal)`, `unique(canal)`

### `marts.mart_compradores_clase`

| Columna | Descripción |
|---|---|
| `racha_maxima` | Mayor número de meses consecutivos con OC (técnica de huecos e islas). |
| `cuota_proveedor_principal` | Neto del proveedor con más neto / neto del comprador en la clase. |

Pruebas: `combinacion_unica`

### `marts.mart_disponibilidad_metricas`

Pruebas: `combinacion_unica`

### `marts.mart_mercado_clase`

| Columna | Descripción |
|---|---|
| `ordenes` | OC de actividad distintas en el corte. Aditiva entre meses, regiones y canales de una misma entidad; no entre clases ni productos. |
| `monetarias` | OC de actividad que superan la cascada monetaria. |
| `neto` | Σ totalLineaNeto de las OC monetarias (CLP nominales, DECIMAL(38,13)). NULL si no hay OC monetarias: dato ausente, no cero. |
| `cobertura_oc` | monetarias / ordenes. |
| `cobertura_neto` | neto / neto CLP observable antes de conciliar. NULL (no evaluable) si algún neto observable es negativo o el denominador es 0. |
| `n` | Soporte de la distribución: OC monetarias del corte (igual a monetarias). |
| `p50` | Mediana del neto por OC. Percentil lineal en (n − 1)p. Publicable si mediana_publicable. |
| `ric` | Rango intercuartílico P75 − P25. |
| `mediana_publicable` | n ≥ var umbral_mediana_n (50, aprobado provisionalmente). |
| `prov_clp_hhi` | HHI de proveedores por neto: 10.000 × Σ sᵢ², sᵢ = neto del proveedor / neto del corte. NULL si no es válido (ver prov_clp_estado_hhi). |
| `prov_min_sin_una` | HHI de proveedores mínimo al retirar una OC monetaria: 10.000 × (S − 2ax + x²) / (T − x)². |
| `prov_max_sin_una` | HHI de proveedores máximo al retirar una OC monetaria. |
| `prov_clp_hhi_amplitud_relativa` | (prov_max_sin_una − prov_min_sin_una) / prov_clp_hhi. |
| `prov_clp_hhi_sensibilidad` | Baja sensibilidad a la exclusión de una orden si la amplitud relativa ≤ 0,20. No implica estabilidad temporal ni representatividad. |
| `advertencia_cobertura` | Cobertura baja (< 90 %) o no evaluable. Advertencia visible, nunca filtro. |

Pruebas: `combinacion_unica`, `filtros_reproducen_marts`, `metricas_validas`

### `marts.mart_mercado_producto`

| Columna | Descripción |
|---|---|
| `ordenes` | OC de actividad distintas en el corte. Aditiva entre meses, regiones y canales de una misma entidad; no entre clases ni productos. |
| `monetarias` | OC de actividad que superan la cascada monetaria. |
| `neto` | Σ totalLineaNeto de las OC monetarias (CLP nominales, DECIMAL(38,13)). NULL si no hay OC monetarias: dato ausente, no cero. |
| `cobertura_oc` | monetarias / ordenes. |
| `cobertura_neto` | neto / neto CLP observable antes de conciliar. NULL (no evaluable) si algún neto observable es negativo o el denominador es 0. |
| `n` | Soporte de la distribución: OC monetarias del corte (igual a monetarias). |
| `p50` | Mediana del neto por OC. Percentil lineal en (n − 1)p. Publicable si mediana_publicable. |
| `ric` | Rango intercuartílico P75 − P25. |
| `mediana_publicable` | n ≥ var umbral_mediana_n (50, aprobado provisionalmente). |
| `prov_clp_hhi` | HHI de proveedores por neto: 10.000 × Σ sᵢ², sᵢ = neto del proveedor / neto del corte. NULL si no es válido (ver prov_clp_estado_hhi). |
| `prov_min_sin_una` | HHI de proveedores mínimo al retirar una OC monetaria: 10.000 × (S − 2ax + x²) / (T − x)². |
| `prov_max_sin_una` | HHI de proveedores máximo al retirar una OC monetaria. |
| `prov_clp_hhi_amplitud_relativa` | (prov_max_sin_una − prov_min_sin_una) / prov_clp_hhi. |
| `prov_clp_hhi_sensibilidad` | Baja sensibilidad a la exclusión de una orden si la amplitud relativa ≤ 0,20. No implica estabilidad temporal ni representatividad. |
| `advertencia_cobertura` | Cobertura baja (< 90 %) o no evaluable. Advertencia visible, nunca filtro. |

Pruebas: `combinacion_unica`, `filtros_reproducen_marts`, `metricas_validas`

### `marts.registro_funciones`

Pruebas: `filtros_reproducen_marts`, `sin_identificadores_de_proveedores`

## Esquema `auditoria`

| Modelo | Materialización | Descripción | Depende de |
|---|---|---|---|
| `audit_construccion` | table |  |  |
| `audit_cruce_demanda_ag` | table |  | mart_accesibilidad_organismo, stg_accesibilidad__organismo |
| `audit_reconciliacion_accesibilidad` | table |  | acc_anual, acc_mes, acc_region, mart_accesibilidad_producto, region_etiquetas |
| `audit_reconciliacion_segmentacion` | table |  | mart_cobertura_nacional, mart_mercado_clase, mart_mercado_producto, seg_cobertura_nacional, seg_mecanismos, seg_mensual, seg_productos, seg_segmentos |

### `auditoria.audit_cruce_demanda_ag`

Pruebas: `cruce_demanda_ag`

### `auditoria.audit_reconciliacion_accesibilidad`

Pruebas: `reconciliacion_accesibilidad`

### `auditoria.audit_reconciliacion_segmentacion`

Pruebas: `reconciliacion_segmentacion`

## Linaje

```mermaid
flowchart LR
  subgraph fuentes
    source_chile_procurement_accesibilidad_cohortes[accesibilidad.cohortes]
    source_chile_procurement_accesibilidad_enlaces[accesibilidad.enlaces]
    source_chile_procurement_accesibilidad_ordenes[accesibilidad.ordenes]
    source_chile_procurement_accesibilidad_organismo[accesibilidad.organismo]
    source_chile_procurement_accesibilidad_participaciones[accesibilidad.participaciones]
    source_chile_procurement_accesibilidad_solicitudes[accesibilidad.solicitudes]
    source_chile_procurement_chilecompra_licitaciones_ti[chilecompra.licitaciones_ti]
    source_chile_procurement_chilecompra_ordenes_de_compra[chilecompra.ordenes_de_compra]
    source_chile_procurement_privado_proveedores_oc[privado.proveedores_oc]
    source_chile_procurement_referencias_catalogo_clase[referencias.catalogo_clase]
    source_chile_procurement_referencias_catalogo_producto[referencias.catalogo_producto]
    source_chile_procurement_referencias_directorio_sectores[referencias.directorio_sectores]
    source_chile_procurement_referencias_oc_excluidas[referencias.oc_excluidas]
  end
  subgraph seeds
    seed_chile_procurement_comunas_cut[comunas_cut]
    seed_chile_procurement_empresas_ti_verificadas[empresas_ti_verificadas]
    seed_chile_procurement_mecanismos[mecanismos]
    seed_chile_procurement_region_etiquetas[region_etiquetas]
    seed_chile_procurement_regiones[regiones]
    seed_chile_procurement_tipos_institucionales_2025[tipos_institucionales_2025]
  end
  subgraph staging
    model_chile_procurement_stg_accesibilidad__cohortes[stg_accesibilidad__cohortes]
    model_chile_procurement_stg_accesibilidad__enlaces[stg_accesibilidad__enlaces]
    model_chile_procurement_stg_accesibilidad__ordenes[stg_accesibilidad__ordenes]
    model_chile_procurement_stg_accesibilidad__organismo[stg_accesibilidad__organismo]
    model_chile_procurement_stg_accesibilidad__participaciones[stg_accesibilidad__participaciones]
    model_chile_procurement_stg_accesibilidad__solicitudes[stg_accesibilidad__solicitudes]
    model_chile_procurement_stg_chilecompra__oc_lineas[stg_chilecompra__oc_lineas]
    model_chile_procurement_stg_referencias__catalogo_clase[stg_referencias__catalogo_clase]
    model_chile_procurement_stg_referencias__catalogo_producto[stg_referencias__catalogo_producto]
    model_chile_procurement_stg_referencias__oc_excluidas[stg_referencias__oc_excluidas]
  end
  subgraph intermediate
    model_chile_procurement_int_metricas__clase_anual[int_metricas__clase_anual]
    model_chile_procurement_int_metricas__clase_canal[int_metricas__clase_canal]
    model_chile_procurement_int_metricas__clase_mes[int_metricas__clase_mes]
    model_chile_procurement_int_metricas__clase_region[int_metricas__clase_region]
    model_chile_procurement_int_metricas__producto_anual[int_metricas__producto_anual]
    model_chile_procurement_int_metricas__producto_canal[int_metricas__producto_canal]
    model_chile_procurement_int_metricas__producto_mes[int_metricas__producto_mes]
    model_chile_procurement_int_metricas__producto_region[int_metricas__producto_region]
    model_chile_procurement_int_oc__cabeceras[int_oc__cabeceras]
    model_chile_procurement_int_oc__lineas[int_oc__lineas]
  end
  subgraph core
    model_chile_procurement_brg_cot_solicitud_oc[brg_cot_solicitud_oc]
    model_chile_procurement_brg_proveedor_rut[brg_proveedor_rut]
    model_chile_procurement_dim_clase[dim_clase]
    model_chile_procurement_dim_mecanismo[dim_mecanismo]
    model_chile_procurement_dim_mes[dim_mes]
    model_chile_procurement_dim_organismo[dim_organismo]
    model_chile_procurement_dim_producto[dim_producto]
    model_chile_procurement_dim_proveedor[dim_proveedor]
    model_chile_procurement_dim_region[dim_region]
    model_chile_procurement_dim_unidad_compra[dim_unidad_compra]
    model_chile_procurement_fct_cot_participacion[fct_cot_participacion]
    model_chile_procurement_fct_cot_solicitud_producto[fct_cot_solicitud_producto]
    model_chile_procurement_fct_oc[fct_oc]
    model_chile_procurement_fct_oc_clase[fct_oc_clase]
    model_chile_procurement_fct_oc_producto[fct_oc_producto]
  end
  subgraph marts
    model_chile_procurement_clasificacion_ti[clasificacion_ti]
    model_chile_procurement_compradores_categoria_ti[compradores_categoria_ti]
    model_chile_procurement_compradores_ti[compradores_ti]
    model_chile_procurement_contexto_licitacion_ti[contexto_licitacion_ti]
    model_chile_procurement_demanda_mensual_compradores_ti[demanda_mensual_compradores_ti]
    model_chile_procurement_demanda_mensual_ti[demanda_mensual_ti]
    model_chile_procurement_demanda_ti[demanda_ti]
    model_chile_procurement_detalle_lineas_ti[detalle_lineas_ti]
    model_chile_procurement_detalle_tipo_ti[detalle_tipo_ti]
    model_chile_procurement_dim_vendedor_ti[dim_vendedor_ti]
    model_chile_procurement_lineas_ti[lineas_ti]
    model_chile_procurement_mart_accesibilidad_organismo[mart_accesibilidad_organismo]
    model_chile_procurement_mart_accesibilidad_producto[mart_accesibilidad_producto]
    model_chile_procurement_mart_cobertura_nacional[mart_cobertura_nacional]
    model_chile_procurement_mart_compradores_clase[mart_compradores_clase]
    model_chile_procurement_mart_disponibilidad_metricas[mart_disponibilidad_metricas]
    model_chile_procurement_mart_exclusiones[mart_exclusiones]
    model_chile_procurement_mart_mercado_clase[mart_mercado_clase]
    model_chile_procurement_mart_mercado_producto[mart_mercado_producto]
    model_chile_procurement_mensual_tipo_ti[mensual_tipo_ti]
    model_chile_procurement_orden_producto_ti[orden_producto_ti]
    model_chile_procurement_ordenes_ti[ordenes_ti]
    model_chile_procurement_productos_ti[productos_ti]
    model_chile_procurement_productos_tipo_ti[productos_tipo_ti]
    model_chile_procurement_registro_funciones[registro_funciones]
    model_chile_procurement_resumen_tipo_ti[resumen_tipo_ti]
    model_chile_procurement_territorial_tipo_ti[territorial_tipo_ti]
    model_chile_procurement_ubicacion_compradores_ti[ubicacion_compradores_ti]
  end
  subgraph auditoria
    model_chile_procurement_audit_construccion[audit_construccion]
    model_chile_procurement_audit_cruce_demanda_ag[audit_cruce_demanda_ag]
    model_chile_procurement_audit_reconciliacion_accesibilidad[audit_reconciliacion_accesibilidad]
    model_chile_procurement_audit_reconciliacion_segmentacion[audit_reconciliacion_segmentacion]
  end
  model_chile_procurement_stg_accesibilidad__organismo --> model_chile_procurement_audit_cruce_demanda_ag
  model_chile_procurement_mart_accesibilidad_organismo --> model_chile_procurement_audit_cruce_demanda_ag
  seed_chile_procurement_region_etiquetas --> model_chile_procurement_audit_reconciliacion_accesibilidad
  model_chile_procurement_mart_accesibilidad_producto --> model_chile_procurement_audit_reconciliacion_accesibilidad
  model_chile_procurement_mart_mercado_clase --> model_chile_procurement_audit_reconciliacion_segmentacion
  model_chile_procurement_mart_mercado_producto --> model_chile_procurement_audit_reconciliacion_segmentacion
  model_chile_procurement_mart_cobertura_nacional --> model_chile_procurement_audit_reconciliacion_segmentacion
  model_chile_procurement_stg_accesibilidad__enlaces --> model_chile_procurement_brg_cot_solicitud_oc
  model_chile_procurement_fct_oc --> model_chile_procurement_brg_cot_solicitud_oc
  source_chile_procurement_privado_proveedores_oc --> model_chile_procurement_brg_proveedor_rut
  source_chile_procurement_referencias_directorio_sectores --> model_chile_procurement_clasificacion_ti
  seed_chile_procurement_tipos_institucionales_2025 --> model_chile_procurement_clasificacion_ti
  model_chile_procurement_compradores_ti --> model_chile_procurement_clasificacion_ti
  model_chile_procurement_ordenes_ti --> model_chile_procurement_compradores_categoria_ti
  model_chile_procurement_demanda_ti --> model_chile_procurement_compradores_categoria_ti
  model_chile_procurement_demanda_ti --> model_chile_procurement_compradores_ti
  source_chile_procurement_chilecompra_licitaciones_ti --> model_chile_procurement_contexto_licitacion_ti
  model_chile_procurement_lineas_ti --> model_chile_procurement_contexto_licitacion_ti
  model_chile_procurement_detalle_tipo_ti --> model_chile_procurement_contexto_licitacion_ti
  model_chile_procurement_demanda_ti --> model_chile_procurement_demanda_mensual_compradores_ti
  model_chile_procurement_demanda_ti --> model_chile_procurement_demanda_mensual_ti
  source_chile_procurement_chilecompra_ordenes_de_compra --> model_chile_procurement_demanda_ti
  source_chile_procurement_chilecompra_licitaciones_ti --> model_chile_procurement_demanda_ti
  model_chile_procurement_ordenes_ti --> model_chile_procurement_demanda_ti
  model_chile_procurement_fct_oc --> model_chile_procurement_demanda_ti
  seed_chile_procurement_comunas_cut --> model_chile_procurement_demanda_ti
  seed_chile_procurement_region_etiquetas --> model_chile_procurement_demanda_ti
  model_chile_procurement_dim_organismo --> model_chile_procurement_demanda_ti
  model_chile_procurement_dim_region --> model_chile_procurement_demanda_ti
  model_chile_procurement_detalle_tipo_ti --> model_chile_procurement_detalle_lineas_ti
  model_chile_procurement_lineas_ti --> model_chile_procurement_detalle_lineas_ti
  model_chile_procurement_fct_oc --> model_chile_procurement_detalle_lineas_ti
  model_chile_procurement_dim_vendedor_ti --> model_chile_procurement_detalle_lineas_ti
  model_chile_procurement_contexto_licitacion_ti --> model_chile_procurement_detalle_lineas_ti
  model_chile_procurement_orden_producto_ti --> model_chile_procurement_detalle_tipo_ti
  model_chile_procurement_demanda_ti --> model_chile_procurement_detalle_tipo_ti
  model_chile_procurement_clasificacion_ti --> model_chile_procurement_detalle_tipo_ti
  model_chile_procurement_dim_unidad_compra --> model_chile_procurement_detalle_tipo_ti
  model_chile_procurement_stg_referencias__catalogo_clase --> model_chile_procurement_dim_clase
  seed_chile_procurement_mecanismos --> model_chile_procurement_dim_mecanismo
  model_chile_procurement_int_oc__lineas --> model_chile_procurement_dim_organismo
  model_chile_procurement_stg_accesibilidad__solicitudes --> model_chile_procurement_dim_organismo
  model_chile_procurement_int_oc__lineas --> model_chile_procurement_dim_producto
  model_chile_procurement_stg_referencias__catalogo_producto --> model_chile_procurement_dim_producto
  source_chile_procurement_privado_proveedores_oc --> model_chile_procurement_dim_proveedor
  seed_chile_procurement_regiones --> model_chile_procurement_dim_region
  model_chile_procurement_int_oc__lineas --> model_chile_procurement_dim_unidad_compra
  model_chile_procurement_stg_accesibilidad__solicitudes --> model_chile_procurement_dim_unidad_compra
  seed_chile_procurement_region_etiquetas --> model_chile_procurement_dim_unidad_compra
  source_chile_procurement_chilecompra_ordenes_de_compra --> model_chile_procurement_dim_vendedor_ti
  source_chile_procurement_privado_proveedores_oc --> model_chile_procurement_dim_vendedor_ti
  source_chile_procurement_chilecompra_licitaciones_ti --> model_chile_procurement_dim_vendedor_ti
  model_chile_procurement_detalle_tipo_ti --> model_chile_procurement_dim_vendedor_ti
  model_chile_procurement_fct_oc --> model_chile_procurement_dim_vendedor_ti
  seed_chile_procurement_empresas_ti_verificadas --> model_chile_procurement_dim_vendedor_ti
  model_chile_procurement_stg_accesibilidad__participaciones --> model_chile_procurement_fct_cot_participacion
  model_chile_procurement_stg_accesibilidad__cohortes --> model_chile_procurement_fct_cot_solicitud_producto
  model_chile_procurement_stg_accesibilidad__solicitudes --> model_chile_procurement_fct_cot_solicitud_producto
  seed_chile_procurement_region_etiquetas --> model_chile_procurement_fct_cot_solicitud_producto
  model_chile_procurement_int_oc__cabeceras --> model_chile_procurement_fct_oc
  model_chile_procurement_int_oc__lineas --> model_chile_procurement_fct_oc_clase
  model_chile_procurement_int_oc__cabeceras --> model_chile_procurement_fct_oc_clase
  model_chile_procurement_int_oc__lineas --> model_chile_procurement_fct_oc_producto
  model_chile_procurement_int_oc__cabeceras --> model_chile_procurement_fct_oc_producto
  model_chile_procurement_fct_oc_clase --> model_chile_procurement_int_metricas__clase_anual
  model_chile_procurement_fct_oc_clase --> model_chile_procurement_int_metricas__clase_canal
  model_chile_procurement_fct_oc_clase --> model_chile_procurement_int_metricas__clase_mes
  model_chile_procurement_fct_oc_clase --> model_chile_procurement_int_metricas__clase_region
  model_chile_procurement_fct_oc_producto --> model_chile_procurement_int_metricas__producto_anual
  model_chile_procurement_fct_oc_producto --> model_chile_procurement_int_metricas__producto_canal
  model_chile_procurement_fct_oc_producto --> model_chile_procurement_int_metricas__producto_mes
  model_chile_procurement_fct_oc_producto --> model_chile_procurement_int_metricas__producto_region
  model_chile_procurement_int_oc__lineas --> model_chile_procurement_int_oc__cabeceras
  model_chile_procurement_stg_referencias__oc_excluidas --> model_chile_procurement_int_oc__cabeceras
  seed_chile_procurement_region_etiquetas --> model_chile_procurement_int_oc__cabeceras
  model_chile_procurement_stg_chilecompra__oc_lineas --> model_chile_procurement_int_oc__lineas
  model_chile_procurement_stg_referencias__catalogo_producto --> model_chile_procurement_int_oc__lineas
  source_chile_procurement_chilecompra_ordenes_de_compra --> model_chile_procurement_lineas_ti
  model_chile_procurement_detalle_tipo_ti --> model_chile_procurement_lineas_ti
  model_chile_procurement_fct_oc_producto --> model_chile_procurement_lineas_ti
  model_chile_procurement_fct_oc --> model_chile_procurement_lineas_ti
  model_chile_procurement_fct_cot_solicitud_producto --> model_chile_procurement_mart_accesibilidad_organismo
  model_chile_procurement_fct_cot_participacion --> model_chile_procurement_mart_accesibilidad_organismo
  model_chile_procurement_fct_oc_producto --> model_chile_procurement_mart_accesibilidad_organismo
  model_chile_procurement_dim_organismo --> model_chile_procurement_mart_accesibilidad_organismo
  model_chile_procurement_fct_cot_solicitud_producto --> model_chile_procurement_mart_accesibilidad_producto
  model_chile_procurement_fct_cot_participacion --> model_chile_procurement_mart_accesibilidad_producto
  model_chile_procurement_fct_oc_clase --> model_chile_procurement_mart_cobertura_nacional
  model_chile_procurement_fct_oc --> model_chile_procurement_mart_cobertura_nacional
  model_chile_procurement_fct_oc_clase --> model_chile_procurement_mart_compradores_clase
  model_chile_procurement_dim_organismo --> model_chile_procurement_mart_compradores_clase
  model_chile_procurement_mart_mercado_producto --> model_chile_procurement_mart_disponibilidad_metricas
  model_chile_procurement_mart_accesibilidad_producto --> model_chile_procurement_mart_disponibilidad_metricas
  model_chile_procurement_fct_oc --> model_chile_procurement_mart_exclusiones
  model_chile_procurement_int_metricas__clase_anual --> model_chile_procurement_mart_mercado_clase
  model_chile_procurement_int_metricas__clase_mes --> model_chile_procurement_mart_mercado_clase
  model_chile_procurement_int_metricas__clase_region --> model_chile_procurement_mart_mercado_clase
  model_chile_procurement_int_metricas__clase_canal --> model_chile_procurement_mart_mercado_clase
  model_chile_procurement_dim_clase --> model_chile_procurement_mart_mercado_clase
  model_chile_procurement_int_metricas__producto_anual --> model_chile_procurement_mart_mercado_producto
  model_chile_procurement_int_metricas__producto_mes --> model_chile_procurement_mart_mercado_producto
  model_chile_procurement_int_metricas__producto_region --> model_chile_procurement_mart_mercado_producto
  model_chile_procurement_int_metricas__producto_canal --> model_chile_procurement_mart_mercado_producto
  model_chile_procurement_dim_producto --> model_chile_procurement_mart_mercado_producto
  model_chile_procurement_demanda_ti --> model_chile_procurement_mensual_tipo_ti
  model_chile_procurement_clasificacion_ti --> model_chile_procurement_mensual_tipo_ti
  model_chile_procurement_resumen_tipo_ti --> model_chile_procurement_mensual_tipo_ti
  model_chile_procurement_ordenes_ti --> model_chile_procurement_orden_producto_ti
  model_chile_procurement_fct_oc_producto --> model_chile_procurement_orden_producto_ti
  model_chile_procurement_dim_producto --> model_chile_procurement_orden_producto_ti
  model_chile_procurement_demanda_ti --> model_chile_procurement_orden_producto_ti
  model_chile_procurement_dim_clase --> model_chile_procurement_ordenes_ti
  model_chile_procurement_dim_producto --> model_chile_procurement_ordenes_ti
  model_chile_procurement_fct_oc_clase --> model_chile_procurement_ordenes_ti
  model_chile_procurement_fct_oc_producto --> model_chile_procurement_ordenes_ti
  model_chile_procurement_orden_producto_ti --> model_chile_procurement_productos_ti
  model_chile_procurement_detalle_tipo_ti --> model_chile_procurement_productos_tipo_ti
  model_chile_procurement_fct_oc_clase --> model_chile_procurement_registro_funciones
  model_chile_procurement_fct_oc_producto --> model_chile_procurement_registro_funciones
  model_chile_procurement_fct_cot_solicitud_producto --> model_chile_procurement_registro_funciones
  model_chile_procurement_fct_cot_participacion --> model_chile_procurement_registro_funciones
  model_chile_procurement_demanda_ti --> model_chile_procurement_resumen_tipo_ti
  model_chile_procurement_clasificacion_ti --> model_chile_procurement_resumen_tipo_ti
  source_chile_procurement_accesibilidad_cohortes --> model_chile_procurement_stg_accesibilidad__cohortes
  source_chile_procurement_accesibilidad_enlaces --> model_chile_procurement_stg_accesibilidad__enlaces
  source_chile_procurement_accesibilidad_ordenes --> model_chile_procurement_stg_accesibilidad__ordenes
  source_chile_procurement_accesibilidad_organismo --> model_chile_procurement_stg_accesibilidad__organismo
  source_chile_procurement_accesibilidad_participaciones --> model_chile_procurement_stg_accesibilidad__participaciones
  source_chile_procurement_accesibilidad_solicitudes --> model_chile_procurement_stg_accesibilidad__solicitudes
  source_chile_procurement_chilecompra_ordenes_de_compra --> model_chile_procurement_stg_chilecompra__oc_lineas
  source_chile_procurement_privado_proveedores_oc --> model_chile_procurement_stg_chilecompra__oc_lineas
  source_chile_procurement_referencias_catalogo_clase --> model_chile_procurement_stg_referencias__catalogo_clase
  source_chile_procurement_referencias_catalogo_producto --> model_chile_procurement_stg_referencias__catalogo_producto
  source_chile_procurement_referencias_oc_excluidas --> model_chile_procurement_stg_referencias__oc_excluidas
  model_chile_procurement_demanda_ti --> model_chile_procurement_territorial_tipo_ti
  model_chile_procurement_clasificacion_ti --> model_chile_procurement_territorial_tipo_ti
  model_chile_procurement_demanda_ti --> model_chile_procurement_ubicacion_compradores_ti
```
