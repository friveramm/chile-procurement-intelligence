# Capa analítica · DuckDB + dbt Core

[Propuesta de arquitectura](arquitectura_analitica.md) · [Diccionario de datos y linaje](diccionario_datos.md) · [Informe de validación](informe_validacion.md) · [Umbrales de publicación](umbrales_publicacion.md)

La capa analítica integra en una base DuckDB local las OC de 2025, el catálogo ONU y los resultados de Commercial Accessibility. Las transformaciones se escriben como modelos dbt en [dbt/](../dbt/). Python conserva la ingesta, la seudonimización, la orquestación y las verificaciones independientes.

## 1. Construcción

```bash
/usr/bin/python3.14 -m venv .venv-dbt
.venv-dbt/bin/pip install -r dbt/requirements.txt -e ".[warehouse]"
.venv-dbt/bin/python -m chile_procurement.warehouse.construir          # referencias, dbt build, docs y publicación
.venv-dbt/bin/python -m chile_procurement.warehouse.verificar          # precisión decimal y auditorías
.venv-dbt/bin/python -m chile_procurement.warehouse.verificar_filtros  # filtros combinados frente a Python
.venv-dbt/bin/python -m unittest tests.warehouse.test_funciones
cd dbt && ../.venv-dbt/bin/dbt docs serve                              # documentación y linaje en el navegador
```

Requisitos: los Parquet de OC de 2025, las referencias de 2026-12-12, las salidas de `data/processed/accesibilidad/2025/` y la clave privada `data/private/accesibilidad.key` del piloto. Sin esa clave, los alias no coincidirían con los del piloto de accesibilidad.

[construir.py](../src/chile_procurement/warehouse/construir.py) realiza cuatro pasos:

1. Exporta el catálogo y las listas de exclusión a Parquet y genera el mapeo privado de alias con [referencias.py](../src/chile_procurement/warehouse/referencias.py).
2. Ejecuta `dbt build` (seeds, modelos y pruebas en orden de dependencias) y `dbt docs generate` sobre `data/warehouse/.construccion/chile_procurement.duckdb`.
3. Publica con `os.replace` en `data/warehouse/chile_procurement.duckdb` solo si todo pasa y no queda un WAL pendiente.
4. Informa tiempos, memoria y los nodos más lentos.

Los umbrales se cambian sin editar SQL, por ejemplo con `--vars '{umbral_mediana_n: 30}'`.

**Por qué el archivo temporal tiene el mismo nombre.** dbt-duckdb escribe las referencias como `"chile_procurement"."core"."fct_oc"`, y DuckDB toma el nombre de la base del nombre del archivo. Construir en `otra_base.duckdb` y renombrarla rompería las vistas. Por eso se construye en otra carpeta con el mismo nombre.

### Entornos y versiones

| Entorno | Uso | Versiones |
|---|---|---|
| `.venv` | Ingesta y pilotos (sin cambios) | PyArrow 24.0.0 |
| `.venv-dbt` | Capa analítica | dbt-core 1.12.7, dbt-duckdb 1.11.1, duckdb 2.0.1, dbt-adapters 1.25.0, PyArrow 24.0.0 ([fijadas](../dbt/requirements.txt)) |

- **DuckDB 2.0.1** coincide con el driver JDBC que descarga DBeaver 26.3.0 (`org.duckdb:duckdb_jdbc` 2.0.1.0).
- **dbt Core 1.12** (Apache 2.0) tiene [soporte activo hasta el 15-07-2027](https://docs.getdbt.com/docs/dbt-versions). No se usa dbt v2: su distribución completa es propietaria y las fuentes oficiales no confirman soporte para dbt-duckdb ([preguntas frecuentes de licencias](https://www.getdbt.com/licenses-faq)).
- **Compatibilidad dbt-duckdb y DuckDB 2.x.** dbt-duckdb vuelve a ejecutar `SET` con los `settings` en cada cursor, y DuckDB 2.x rechaza cambiar `temp_directory` después de usarlo. Por eso el [perfil](../dbt/profiles.yml) declara `memory_limit: 1GB`, `threads: 2` y `temp_directory` en `config_options`, que se aplican una sola vez. `threads: 1` del perfil es otra cosa: el número de modelos que dbt ejecuta en paralelo.
- **DuckDB 2.0** exige terminar de leer un resultado antes de la siguiente consulta en la misma conexión, y no acepta la forma abreviada `UNPIVOT INCLUDE NULLS (subconsulta)`. Se usan `fetchall()` y la forma estándar `FROM (…) UNPIVOT INCLUDE NULLS (…)`.

## 2. Capas y responsabilidades

```mermaid
flowchart LR
  P[Parquet originales<br/>OC 2025] --> S[staging<br/>vistas]
  R[referencias.py<br/>catálogo, exclusiones, alias HMAC] --> S
  A[Salidas del piloto<br/>de accesibilidad] --> S
  E[seeds<br/>regiones, mecanismos, regresión] --> I
  S --> I[intermediate<br/>reglas de negocio]
  I --> C[core<br/>hechos y dimensiones]
  C --> M[marts<br/>métricas por corte]
  C --> F[funciones de tabla<br/>filtros combinados]
  M --> X[auditoria<br/>reconciliación]
  E --> X
```

| Esquema | Materialización | Regla |
|---|---|---|
| `staging` | Vistas sobre Parquet | Una fila por fila de origen. Solo nombres, tipos y seudonimización. No hay reglas de negocio |
| `intermediate` | Tablas, salvo `int_oc__lineas` | Cada regla aprobada se implementa una sola vez. `int_oc__cabeceras` contiene la población de actividad y la cascada monetaria del piloto |
| `core` | Tablas, salvo `fct_oc` | Modelo dimensional con claves conformadas y granos declarados y probados |
| `marts` | Vistas sobre tablas por corte | Métricas listas para consultar. Sin identificadores de proveedores |
| `auditoria` | Tablas | Reconciliación con los pilotos y metadatos de construcción |
| `referencias`, `regresion` | Seeds (CSV versionados) | Regiones, mecanismos y agregados congelados de los pilotos |

**Seudonimización en la primera capa.** El código, el RUT y el nombre original del proveedor se excluyen de `stg_chilecompra__oc_lineas`. Los identificadores se reemplazan por dos alias HMAC-SHA256 calculados en Python con la clave privada:

- `proveedor_key`, sobre el código normalizado, conserva exactamente el actor del piloto de segmentación.
- `proveedor_rut_alias`, sobre el RUT, es el mismo alias del piloto de accesibilidad.

La clave nunca entra a dbt. Si se usara en el SQL, quedaría escrita en `dbt/target/`. La prueba `sin_identificadores_de_proveedores` revisa todas las columnas del modelo y `alias_consistentes_entre_pipelines` comprueba que ambos pipelines producen el mismo alias para las mismas OC.

## 3. Modelo dimensional

```mermaid
erDiagram
  dim_organismo ||--o{ dim_unidad_compra : agrupa
  dim_unidad_compra ||--o{ fct_oc : emite
  dim_proveedor ||--o{ fct_oc : recibe
  dim_mecanismo ||--o{ fct_oc : canal
  dim_region ||--o{ fct_oc : "región registrada"
  dim_mes ||--o{ fct_oc : "mes de envío"
  fct_oc ||--|{ fct_oc_clase : contiene
  dim_clase ||--o{ fct_oc_clase : clasifica
  fct_oc ||--|{ fct_oc_producto : contiene
  dim_producto ||--o{ fct_oc_producto : identifica
  dim_clase ||--o{ dim_producto : agrupa
  dim_proveedor ||--o{ brg_proveedor_rut : alias
  brg_proveedor_rut }o--o{ fct_cot_participacion : "mismo RUT"
  dim_unidad_compra ||--o{ fct_cot_solicitud_producto : publica
  dim_mes ||--o{ fct_cot_solicitud_producto : "mes de publicación"
  dim_producto ||--o{ fct_cot_solicitud_producto : solicita
  fct_cot_solicitud_producto ||--o{ fct_cot_participacion : recibe
  fct_cot_solicitud_producto ||--o{ brg_cot_solicitud_oc : referencia
  fct_oc ||--o{ brg_cot_solicitud_oc : confirma
```

| Hecho | Grano | Filas (2025) |
|---|---|---:|
| `fct_oc` | OC (todas, con su población marcada) | 1.856.011 |
| `fct_oc_clase` | OC × clase, incluida `SIN_CLASIFICAR` | 2.558.044 |
| `fct_oc_producto` | OC × código de producto | 2.759.711 |
| `fct_cot_solicitud_producto` | Solicitud de Compra Ágil × producto de interés | 27.456 |
| `fct_cot_participacion` | Solicitud × proveedor | 169.098 |

**Decisiones de modelado.**

- **Hechos con claves heredadas.** `fct_oc_clase` y `fct_oc_producto` copian de su cabecera el mes, el organismo, la unidad, la región, el canal y el proveedor. Así cualquier combinación de filtros se aplica sobre una sola tabla, sin uniones que puedan multiplicar filas. Es desnormalización deliberada: las claves pertenecen a la OC y nunca difieren entre sus clases.
- **Puentes para relaciones muchos a muchos.** Una OC tiene varias clases y productos (los hechos OC × clase y OC × producto cumplen esa función). Una solicitud puede citar varias OC (`brg_cot_solicitud_oc`). Un código de proveedor puede tener varios RUT y viceversa (`brg_proveedor_rut`).
- **La región vive en el hecho, no en la unidad.** En 2025, 559 unidades registran más de una región en sus OC, aunque solo el 0,37 % de las OC queda en una región minoritaria. La unidad sí pertenece a un único organismo, lo que comprueba la prueba `unidad_un_organismo`.
- **Dimensión de fecha con dos roles.** `dim_mes` es el mes de envío para las OC y el mes de publicación para las cotizaciones. No se comparan meses de roles distintos sin indicarlo.
- **Organismo y unidad desde dos fuentes.** `dim_organismo` y `dim_unidad_compra` unen las OC y el directorio de cotizaciones y conservan de qué fuente viene cada atributo (`en_oc`, `en_cotizaciones` y `organismo_coincide`).

### Poblaciones

| Población | Definición | Dónde |
|---|---|---|
| Actividad | Estado Aceptada o Recepcion Conforme (var `estados_actividad`) | `en_actividad` en los hechos de OC |
| Monetaria | Actividad y primer motivo `incluida` en la cascada: no listada, bruto positivo, moneda homogénea CLP, netos completos, conciliación ≤ 1 CLP y sin líneas negativas | `es_monetaria`, `motivo` y `neto_monetario` |
| Participación | Solicitud con identificación completa y al menos un participante | `completa` en `fct_cot_solicitud_producto` |
| Selección | Selección coherente | `seleccion = 'coherente'` |
| Vinculación | OC única confirmada en la ventana, en estado de actividad y con neto | `confirmada`, `activa` y `neto_vinculado` |
| Convenio Marco sin clasificar | Líneas con código de producto 0 | Clase `SIN_CLASIFICAR`, visible en totales y en calidad |

## 4. Métricas no aditivas y filtros combinados

HHI, CRk, mediana, percentiles y recuentos distintos **no se suman ni se promedian** entre cortes. [analyses/dbeaver/03](../dbt/analyses/dbeaver/03_metricas_no_aditivas.sql) muestra el error con los datos reales: la suma de los compradores mensuales de catering supera ampliamente a los compradores del año, y el promedio de los HHI mensuales no es el HHI anual.

**Una sola implementación.** [metricas_mercado.sql](../dbt/macros/metricas_mercado.sql) es una macro de dbt que recibe un conjunto de OC y unas columnas de agrupación, y recalcula todo dentro de cada grupo desde el grano OC. La usan:

- **Los marts precalculados** (`mart_mercado_clase`, `mart_mercado_producto`), con cortes de una dimensión: año, mes, región o canal. Cada tipo de corte se materializa en su propio modelo `int_metricas__*`. Unir los cuatro en una consulta procesaba 11 millones de filas y superaba 1 GB de memoria (los percentiles y las funciones de ventana no derraman por completo a disco). Separados, cada uno procesa unos 2,7 millones de filas y la construcción cabe en el límite.
- **La función de tabla `metricas_mercado()`**, creada en la base por el modelo `registro_funciones`, para cualquier combinación de clase o producto, rango de meses, región, organismo, unidad y canal: `FROM metricas_mercado(producto_sel := '90101603', region_sel := '05', canal_sel := 'AG', mes_desde := 7, mes_hasta := 12)`. Sin clase ni producto, cada OC aporta su total. `metricas_accesibilidad()` hace lo mismo para Compra Ágil.

DuckDB valida las tablas al crear una macro. Por eso las funciones de tabla se crean en el `post-hook` de un modelo que depende de los hechos. Así su creación forma parte del grafo y las pruebas que las usan corren después.

### Umbrales y sensibilidad del HHI

Los criterios aprobados de forma provisional son variables de [dbt_project.yml](../dbt/dbt_project.yml) y quedan registrados en `auditoria.audit_construccion`:

| Variable | Valor | Efecto |
|---|---|---|
| `umbral_mediana_n` | 50 | `mediana_publicable` cuando hay al menos 50 OC monetarias en el corte |
| `tolerancia_sensibilidad_hhi` | 0,20 | Etiqueta de sensibilidad del HHI |
| `umbral_cobertura_advertencia` | 0,90 | `advertencia_cobertura`, visible y nunca usada como filtro |
| `min_obs_cola` | 5 | Propuesta pendiente: `p90_publicable`, `p95_publicable` y `p99_publicable` |

**Fórmula de la sensibilidad.** Sea H el HHI monetario del corte y H₋ᵢ el HHI recalculado al retirar la OC i:

- H₋ᵢ = 10.000 × (S − 2aᵢxᵢ + xᵢ²) / (T − xᵢ)², donde T es el neto total, S = Σⱼ aⱼ² la suma de los cuadrados del neto de cada actor, aᵢ el neto total del actor de la OC i y xᵢ el neto de esa OC.
- **Amplitud relativa** = (maxᵢ H₋ᵢ − minᵢ H₋ᵢ) / H, en la columna `prov_clp_hhi_amplitud_relativa`.
- El numerador S − 2aᵢxᵢ + xᵢ² y el denominador (T − xᵢ)² se calculan con enteros `HUGEINT` exactos sobre netos en cienmilésimas de peso. En coma flotante, la resta de números casi iguales perdía cifras y el resultado dependía del orden de las sumas en paralelo.
- Si la amplitud relativa es ≤ 0,20, la etiqueta es **«Baja sensibilidad a la exclusión de una orden»**. En otro caso es «Alta sensibilidad a la exclusión de una orden». Si una sola OC concentra todo el neto o hay peso sin identificar, es «Sensibilidad no evaluable».

La etiqueta no afirma estabilidad temporal ni representatividad estadística. Siempre se muestran H, los extremos `prov_min_sin_una` y `prov_max_sin_una`, el soporte (`monetarias`, `prov_clp_activos`, `prov_clp_activos_positivos`) y la advertencia de cobertura.

**Indicadores no válidos.** El HHI y las cuotas quedan en NULL, con `prov_clp_estado_hhi` explicando por qué, cuando el peso total no es positivo o hay peso sin identificar. CRk queda en NULL con menos de k actores, la cobertura cuando su denominador es nulo o hay negativos, y las medidas de distribución sin OC monetarias. La prueba `metricas_validas` lo verifica en todos los marts. Un HHI con un solo actor vale 10.000, es válido y se marca como «Un solo actor».

## 5. Materialización

Las decisiones se basan en construcciones completas medidas en el equipo de desarrollo (7 GiB de RAM, `memory_limit` de 1 GB, 2 hilos). La comparación de vista frente a tabla se hizo con el mismo código, antes de pasar la influencia a aritmética exacta. La configuración final tarda entre 289 y 313 s ([informe de validación](informe_validacion.md#6-rendimiento)).

| Elemento | Decisión | Fundamento medido |
|---|---|---|
| `int_oc__lineas` | Vista | Como tabla: 1.052 MiB de base y 252 s de construcción. Como vista: 629 MiB y 227 s. Releer los Parquet es más barato que escribir y leer una copia de 5,1 millones de líneas, y las dos construcciones dan los mismos resultados (informe de validación) |
| `int_oc__cabeceras` | Tabla | Agrega 5,1 millones de líneas y la leen tres hechos. Recalcularla en cada uno triplicaría el paso más caro de las OC |
| `fct_oc` | Vista | Solo proyecta columnas de `int_oc__cabeceras`. Materializarla duplicaría 1,8 millones de filas |
| `fct_oc_clase`, `fct_oc_producto` | Tablas | Son la base de los marts y de las consultas de DBeaver con filtros combinados |
| `int_metricas__*` | Tablas, una por corte | Mantienen cada cálculo dentro de 1 GB |
| `mart_mercado_*` | Vistas | Unión de las cuatro tablas por corte, sin duplicar datos |
| Dimensiones, accesibilidad, auditorías | Tablas | Son pequeñas y se consultan con frecuencia |

## 6. DBeaver: conexión y procedimiento seguro

**Conexión.**

1. *Database → New Database Connection → DuckDB*. En *Path*, la ruta absoluta de `data/warehouse/chile_procurement.duckdb`.
2. En *Driver properties*: `duckdb.read_only = true`, `memory_limit = 1GB` y `threads = 2`.
3. En *Edit Driver → Libraries*, fijar `org.duckdb:duckdb_jdbc:2.0.1.0` en lugar de `RELEASE`. Un driver anterior a la versión que escribió el archivo podría no abrirlo.

Las consultas de aprendizaje están en [dbt/analyses/dbeaver/](../dbt/analyses/dbeaver/), en orden: modelo, granos, no aditividad, filtros, validación manual de un indicador, compradores y competencia, accesibilidad y calidad.

**Bloqueos verificados (no supuestos).**

| Situación | Resultado observado |
|---|---|
| Varias conexiones de solo lectura de distintos procesos | Permitido |
| Lector abierto y dbt escribiendo en el mismo archivo | dbt falla con «Could not set lock on file» |
| Conexión de lectura y escritura abierta (modo por defecto de DBeaver) | Bloquea incluso a los lectores de otros procesos |
| Lector JDBC abierto durante `construir.py` | 127 y 115 consultas sin error en dos reconstrucciones. La conexión sigue viendo la versión anterior |
| Conexión nueva con otra aún abierta en el mismo proceso Java | **Sigue viendo la versión anterior**: el driver reutiliza la instancia abierta |
| Conexión nueva tras cerrar todas | Ve la versión recién publicada |

**Procedimiento.**

1. Mantener DBeaver siempre en solo lectura.
2. Ejecutar `construir.py`. No hace falta desconectar, porque escribe en otro archivo y publica al final.
3. Al terminar, en DBeaver: **Disconnect** de la conexión (cerrando los editores que la usen) y luego **Connect**. *Invalidate/Reconnect* con otras pestañas abiertas sobre la misma base puede seguir mostrando la versión anterior.
4. Confirmar la versión con `FROM auditoria.audit_construccion`: `inicio_construccion` e `invocacion_dbt` deben ser los de la última ejecución.
5. No ejecutar `dbt build` directamente sobre el archivo publicado mientras DBeaver esté conectado. Fallará por bloqueo, sin dañar la base.

## 7. Privacidad y publicación

`data/warehouse/` contiene microdatos de OC con códigos de orden y alias de proveedores. Es una base local, ignorada por Git, que no se debe publicar. La clave HMAC y el mapeo de alias viven en `data/private/` con permisos 0600. Los seeds de regresión versionados solo contienen agregados de los pilotos. El dashboard TI se ejecuta exclusivamente en la máquina local y consulta columnas de compradores, productos y órdenes sin identificadores de proveedores. Una publicación externa requeriría preparar agregados específicos.

## Demanda TI de 2025

Los modelos en `dbt/models/marts/ti/` materializan el alcance TI, la clasificación institucional y la evidencia comunal, así como los agregados de compradores, productos, meses y territorio. `marts.detalle_tipo_ti` tiene una fila por orden y producto y permite recalcular indicadores al aplicar filtros simultáneos. `marts.lineas_ti` conserva los ítems originales, las especificaciones de comprador y proveedor y los valores unitarios en moneda publicada, con conciliación por orden-producto. Su texto libre se consulta únicamente de forma local. `marts.dim_vendedor_ti` agrega denominaciones empresariales publicadas o corroboradas, con fuente y alias HMAC. `marts.detalle_lineas_ti` identifica conjuntos detectados y listados pendientes de revisión conservando el monto original. `marts.detalle_lineas_ti` incorpora naturaleza contractual inferida y concepto de cobro, con evidencia textual y contexto deduplicado de `marts.contexto_licitacion_ti`. [Dashboard y reproducción](dashboard_ti_2025.md).

## 8. Limitaciones

- Cubre las OC enviadas en 2025. La región es la de la unidad compradora registrada en la OC, no el lugar de entrega.
- El neto por clase excluye el Convenio Marco sin clasificar (clase `SIN_CLASIFICAR`). Las clases que se compran por Convenio Marco quedan subrepresentadas sin poder medir cuánto.
- La accesibilidad se integra solo para tóner y catering, a partir de las salidas del piloto Python, que sigue siendo su implementación de origen. El SQL la reproduce para habilitar filtros combinados.
- Las métricas en DOUBLE (HHI, cuotas, medias y percentiles) pueden variar en las últimas cifras entre ejecuciones por el orden no determinista de las sumas en paralelo. La mayor variación medida es 7,2 × 10⁻¹⁴ relativa. Los recuentos, los netos DECIMAL y el rango de influencia del HHI son exactos y reproducibles.
- `mart_compradores_clase` es el modelo más costoso (unos 70 s), porque calcula HHI e influencia para 366.540 pares clase × organismo.
- `metricas_mercado()` devuelve cero filas si ninguna OC cumple los filtros.
