# Arquitectura analítica integrada · propuesta

[Piloto de segmentación](piloto_segmentacion_2025.md) · [Método de segmentación](metodo_segmentacion_2025.md) · [Piloto de accesibilidad](piloto_accesibilidad_2025.md) · [Método de accesibilidad](metodo_accesibilidad_2025.md)

**Estado.** Las etapas 0 a 3 están implementadas: la capa analítica se describe en [capa_analitica.md](capa_analitica.md) y su validación en [informe_validacion.md](informe_validacion.md). Este documento conserva la evaluación y la propuesta originales. Cuando difieran, prevalecen la implementación y su documentación. Los umbrales están en [umbrales_publicacion.md](umbrales_publicacion.md). Las cifras marcadas como *verificadas* se recalcularon el 13-12-2026 sobre los Parquet locales de OC de 2025. Las marcadas como *preliminares* usan el código de categoría publicado y no el catálogo, por lo que pueden cambiar al implementar.

## 1. Evaluación de la arquitectura actual

### Componentes

| Componente | Responsabilidad | Evaluación | Propuesta |
|---|---|---|---|
| `ingestion/chilecompra.py`, `ingestion/cotizaciones.py`, `main.py` | Descarga, procedencia (URL, ETag, SHA-256), ZIP → Parquet de texto, cuarentena de filas | Robusta, idempotente y auditable | Se conserva sin cambios |
| `analysis/eda_ordenes_de_compra_2025.py` | EDA y utilidades compartidas: `normalize`, `STATES`, `read_reference`, `cents` | Las utilidades son la base de ambos pilotos | Se conserva como referencia histórica |
| `analysis/segmentacion/` | Población orden–clase, filtro monetario, distribución, cuotas, HHI, influencia | Metodología validada, pero procesa fila a fila en Python con objetos en memoria | La lógica se traslada a SQL para generalizar y el código actual se usa como oráculo de regresión |
| `analysis/accesibilidad/` | Solicitudes, participaciones con alias HMAC, selección, enlace con OC, cohortes | Lógica compleja, validada y acotada a dos productos | Se conserva en Python y sus salidas entran como fuente a la capa analítica |
| `*/verificar.py` | Recálculo independiente con biblioteca estándar y SQLite | Es la principal garantía de exactitud | Se conservan como verificación independiente |

### Fortalezas que deben preservarse

- La trazabilidad de versiones de cada archivo y la conservación de los originales.
- Los controles explícitos de cardinalidad: orden única entre meses, par orden–ítem único, cabecera coherente y mes de envío igual al del archivo.
- La cascada de motivos de exclusión monetaria, con un primer motivo por orden.
- La aritmética decimal exacta y la conciliación hasta 1 CLP.
- El recálculo independiente y la separación entre los hechos observados y su interpretación.

### Limitaciones para generalizar

1. **Escala y memoria.** `segmentacion/base.py` construye un objeto Python por orden y clase. Para dos clases son unas 47.000 filas. Para las 1.981 clases con actividad serían 2.531.782 objetos con `Decimal` y diccionarios (recuento verificado en la prueba DuckDB). El equipo tiene 7 GiB de RAM y unos 2 GiB libres durante la revisión.
2. **Métricas no aditivas bajo filtros.** HHI, CRk, percentiles y recuentos de actores distintos no se pueden sumar entre cortes. Las tablas actuales son anchas y precalculadas para un corte fijo. No admiten combinar año, mes, región, organismo y mecanismo sin recalcular desde el grano transaccional.
3. **Lógica de OC duplicada.** La lectura de cabeceras, los controles y la cascada monetaria se repiten en `segmentacion/base.py:population` y `accesibilidad/base.py:orders`. Comparten funciones auxiliares, pero no una tabla única de órdenes validadas.
4. **Alcance fijo en el código.** `PILOT`, `PRODUCTS`, 2025 y `END` están escritos como constantes.
5. **Sin dimensiones comunes.** Los pilotos usan nombres y claves distintos para el mismo concepto (ver la tabla siguiente).
6. **Documentación.** Los métodos enlazaban las pruebas en su ubicación anterior a `tests/`. Se corrigieron los enlaces en esta revisión.

### Consistencia de definiciones entre pilotos

| Concepto | Segmentación | Accesibilidad | Decisión propuesta |
|---|---|---|---|
| Comprador | `CodigoOrganismoPublico` de la OC | Unidad de COT → organismo según el directorio actual | Dimensión común de organismo con clave `CodigoOrganismoPublico`. El directorio actúa como puente unidad–organismo para COT |
| Proveedor | `CodigoProveedor`, alias consecutivo por clase, no enlazable entre clases | HMAC-SHA256 del RUT (`RutSucursal` en OC) | Clave transaccional `CodigoProveedor` para reproducir el piloto y alias HMAC como atributo para enlazar con COT. *Verificado:* 72.951 códigos frente a 72.931 RUT válidos, con 6 códigos con más de un RUT, 26 RUT con más de un código y 827 pares con RUT inválido |
| Mes | `FechaEnvio` de la OC | `FechaPublicacionParaCotizar` de la solicitud | Dimensión de fecha con dos roles explícitos. No se comparan meses de roles distintos sin indicarlo |
| Región | No se usó | `Región Unidad de Compra` del directorio, versión posterior a 2025 | Para OC, `RegionUnidadCompra` registrada en cada orden y normalizada. Para COT, se mantiene el directorio hasta validar la columna `Region` de COT |
| Mecanismo | `CodigoAbreviadoTipoOC` y desagregación de SE por `ProcedenciaOC` | Solo AG | Dimensión común con la función `channel` del piloto |
| Neto | Orden–clase. Suma de líneas de la clase con orden incluida | Orden–producto. Mismo filtro `reason` | Igual regla, dos granos. Se documenta que el neto por clase no se obtiene sumando recuentos por producto |
| Distribución | `distribution`: percentiles lineales en (n − 1)p | Reutiliza la misma función | Coherente. En SQL equivale a `quantile_cont`, lo que se comprobará en la regresión |
| HHI | 10.000 Σ sᵢ², con cuota por neto o por órdenes | Misma fórmula, con cuota por participaciones o neto vinculado | Coherente. Cada uso declara su base y su población |

### Hechos verificados en esta revisión

- **Reconciliación nacional.** El recuento independiente de cabeceras de 2025 encontró 1.856.011 órdenes, de las cuales 1.834.633 estaban en estados de actividad. Coincide con la suma de `cobertura_nacional` del piloto, cuyas órdenes monetarias suman 1.812.725, igual que el diagnóstico.
- **Jerarquía de compradores.** De las 5.773 unidades de compra con actividad en 2025, ninguna aparece en más de un organismo y hay 1.164 organismos. La relación unidad → organismo se puede modelar como jerarquía.
- **Región.** `RegionUnidadCompra` tiene 32 etiquetas para 16 regiones, con dos convenciones de nombre y espacios finales. Tras normalizar, 559 unidades registran más de una región en el año. Solo 6.804 órdenes (0,37 %) quedan en una región minoritaria de su unidad. Por eso la región se trata como un atributo de la orden y no como un atributo fijo de la unidad.
- **Mecanismos en actividad.** AG 774.778, SE 736.542, CM 188.202, TD 125.503, CC 9.368 y CT 240 órdenes.
- **Clasificación.** 187.992 órdenes de actividad tienen al menos una línea sin clase, lo que es coherente con las 188.202 órdenes CM del piloto.
- **Pruebas.** Las 9 pruebas unitarias existentes pasan.

## 2. Propuesta de arquitectura

### ¿Por qué una capa SQL declarativa?

El trabajo pasa de responder preguntas sobre dos segmentos a servir un producto con filtros. Para eso se necesitan tres capacidades que el código actual no ofrece de forma económica:

- **Un grano transaccional consultable** desde el que recalcular métricas no aditivas para cualquier corte.
- **Reglas de negocio escritas una sola vez**, con tablas intermedias reutilizables por todas las vistas.
- **Pruebas de datos declarativas**, como unicidad, integridad referencial y valores aceptados, en cada capa.

### Alternativas

| Opción | Beneficios | Costos | Evaluación |
|---|---|---|---|
| A. Extender Python/PyArrow | Sin dependencias nuevas. Reutiliza código validado | Memoria, código procedimental extenso y precálculo combinatorio para cada filtro | No escala al catálogo completo con 6 GB |
| B. DuckDB con un ejecutor Python propio | Una sola dependencia. Lee Parquet sin copiarlo, permite derrames a disco y ofrece `DECIMAL(38, s)`, ventanas y `quantile_cont` | Habría que programar el orden de dependencias, las pruebas y la documentación | Viable y liviana |
| **C. DuckDB + dbt Core** | Lo anterior y además un grafo de dependencias con `ref()`, pruebas genéricas y singulares, *seeds*, documentación con linaje y convenciones de la industria | Unas 25 dependencias directas de dbt-core, aprender Jinja y dos puntos de entrada (`main.py` y `dbt build`) | **Recomendada.** Es gratuita (Apache 2.0) y demuestra Analytics Engineering en el portafolio |

**Versiones consultadas en PyPI el 13-12-2026.** duckdb 2.0.1 (20-11-2026), dbt-core 1.12.8 (02-12-2026) y dbt-duckdb 1.11.1 (26-10-2026). Las tres declaran compatibilidad con Python 3.14. dbt-duckdb exige `duckdb>=1.0.0` sin límite superior. La prueba de concepto fijó dbt-core 1.12.7, dbt-duckdb 1.11.1 y duckdb 2.0.1 en `.venv-dbt`. Son compatibles si los límites de DuckDB se declaran en `config_options` ([detalle](capa_analitica.md#entornos-y-versiones)). Se usa dbt Core v1, bajo licencia Apache 2.0, y no dbt v2.

### Qué no cambia

- La ingesta Python y su procedencia.
- El pipeline de accesibilidad. Sus Parquet de `data/processed/accesibilidad/2025/` pasan a ser fuentes de dbt. Reescribirlo en SQL no aporta ventajas mientras cubra dos productos.
- La clave HMAC, que permanece en Python y en `data/private/`. DuckDB no necesita conocerla.
- Los verificadores independientes y las pruebas unitarias.

### Flujo

```mermaid
flowchart LR
  A[ChileCompra<br/>ZIP públicos] -->|main.py| B[(data/raw<br/>Parquet texto)]
  B -->|Python| P[Accesibilidad<br/>HMAC y cohortes]
  P --> C[(data/processed<br/>accesibilidad)]
  B --> S[staging<br/>vistas sobre Parquet]
  C --> S
  R[seeds<br/>mapeos y referencias] --> S
  S --> I[intermediate<br/>reglas de negocio]
  I --> M[marts<br/>hechos y dimensiones]
  M --> X[exposición<br/>agregados publicables]
  X --> D[Dashboard]
  V[verificar.py<br/>pilotos Python] -. regresión .-> M
```

### Estructura propuesta

```text
dbt/                      proyecto dbt (SQL, YAML y seeds)
  models/staging/         1:1 con cada fuente, solo tipado y normalización
  models/intermediate/    reglas validadas en los pilotos
  models/marts/core/      hechos y dimensiones
  models/marts/dashboard/ agregados para las cinco vistas
  seeds/                  regiones, mecanismos, estados y referencias de regresión
  tests/                  pruebas singulares de conciliación
data/warehouse/           base DuckDB local, ignorada por Git
data/marts/               Parquet agregados publicables, ignorados por Git
```

`profiles.yml` vivirá en `dbt/` con rutas relativas, sin credenciales. DuckDB se configura con `memory_limit` y `temp_directory` para no superar la RAM disponible.

### Responsabilidad de cada capa

| Capa | Regla | Ejemplos |
|---|---|---|
| **Staging** (vistas) | Sin reglas de negocio. Solo se renombra, tipa y normaliza texto. Se conserva una fila por fila de origen | `stg_oc__lineas`, `stg_cot__filas`, `stg_ref__oc_excluidas`, `stg_ref__catalogo`, `stg_acc__cohortes` |
| **Intermediate** (tablas) | Se aplican los criterios aprobados, cada uno una sola vez | `int_oc__cabeceras` (una fila por OC, canal, región y motivo de exclusión), `int_oc__lineas_clasificadas`, `int_oc__orden_clase`, `int_oc__orden_producto` |
| **Marts core** | Modelo dimensional con claves y granos declarados | `fct_oc`, `fct_oc_clase`, `fct_oc_producto`, `fct_cot_*`, `dim_*` |
| **Marts dashboard** | Agregados por corte permitido, publicables | `mart_mercado_*`, `mart_compradores_*`, `mart_competencia_*`, `mart_accesibilidad_*`, `mart_calidad_*` |

El catálogo ONU está en XLSX. Se propone que un paso Python ya existente (`catalog`, que valida el SHA-256) lo exporte una vez a Parquet en la carpeta de referencias. Así se evita una extensión adicional de DuckDB.

## 3. Modelo dimensional

### Conceptos

- **Grano.** Es lo que representa una fila. Se declara antes que las columnas, porque determina qué se puede sumar.
- **Hecho.** Es una tabla de eventos medibles, como órdenes, pares orden–clase o participaciones.
- **Dimensión.** Es el contexto por el que se filtra, como mes, clase, organismo, región o mecanismo.
- **Tabla puente.** Resuelve una relación muchos a muchos. Una OC puede contener varias clases y una solicitud varios productos.
- **Dimensión conformada.** Es una misma dimensión que comparten varios hechos, lo que permite cruzar las vistas de mercado y de accesibilidad.
- **Rol.** La misma dimensión de fecha cumple el rol de mes de envío en OC y de mes de publicación en COT.

### Hechos

| Tabla | Grano | Medidas | Indicadores de población |
|---|---|---|---|
| `fct_oc` | Una OC | Neto total de cabecera, líneas, monedas | `en_actividad`, `es_monetaria`, `motivo_exclusion`, `tiene_linea_sin_clase` |
| `fct_oc_clase` | OC × clase (incluido el miembro «Sin clasificar») | Neto de las líneas de la clase, líneas, discrepancias cantidad × precio | Heredados de `fct_oc` |
| `fct_oc_producto` | OC × código de producto | Neto de las líneas del producto | Heredados de `fct_oc` |
| `fct_cot_solicitud` | Solicitud de Compra Ágil (tóner y catering) | Participantes, códigos | `poblacion` (único o múltiple), `seleccion`, `resultado` |
| `fct_cot_participacion` | Solicitud × proveedor (alias) | Marcas de selección | Base de participación |
| `brg_solicitud_producto` | Solicitud × producto | Filas | Puente M:N |
| `brg_solicitud_oc` | Solicitud × producto × OC referenciada | Días, coincidencias | `estricta`, `activa`, neto vinculado |

`fct_oc_clase` funciona como hecho y como puente. Resuelve la relación OC ↔ clase y conserva la unidad analítica validada en el piloto (orden–clase). Una OC con dos clases aparece dos veces, de modo que **el total de órdenes del mercado es un recuento distinto, no la suma de las órdenes por clase**.

### Dimensiones

| Dimensión | Clave | Atributos y notas |
|---|---|---|
| `dim_mes` | AAAA-MM | Año, mes y marca de mes cerrado. Roles: envío OC y publicación COT |
| `dim_producto` | Código de texto sin truncar | Nombre, clase, código local de nueve dígitos y versión del catálogo (SHA-256) |
| `dim_clase` | `IDCategoria` | Tipo, Nivel1–3 y etiqueta canónica cuando hay ambigüedad. Miembro especial `SIN_CLASIFICAR_CM` |
| `dim_organismo` | `CodigoOrganismoPublico` | Nombre más frecuente y sector |
| `dim_unidad_compra` | `CodigoUnidadCompra` | Organismo (jerarquía verificada en 2025) |
| `dim_region` | Código de región (16) | Desde la *seed* de normalización de las 32 etiquetas. Se interpreta como región de la unidad registrada en la OC, no como lugar de entrega |
| `dim_mecanismo` | Canal | AG, TD, CC, CM, CT y SE pública, privada, convenio marco u otras, según la *seed* que replica `channel` |
| `dim_proveedor` | `CodigoProveedor` | Alias HMAC cuando el RUT es válido. **Privada, nunca publicada** |

### Diagrama de relaciones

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
  dim_unidad_compra ||--o{ fct_cot_solicitud : publica
  dim_mes ||--o{ fct_cot_solicitud : "mes de publicación"
  fct_cot_solicitud ||--|{ brg_solicitud_producto : solicita
  dim_producto ||--o{ brg_solicitud_producto : identifica
  fct_cot_solicitud ||--o{ fct_cot_participacion : recibe
  dim_proveedor ||--o{ fct_cot_participacion : participa
  fct_cot_solicitud ||--o{ brg_solicitud_oc : referencia
  fct_oc ||--o{ brg_solicitud_oc : confirma
```

### Poblaciones

Las poblaciones se representan como columnas booleanas o categóricas en los hechos, no como tablas copiadas. Cada métrica declara su filtro. Así se evita que dos vistas usen sin advertirlo denominadores distintos.

| Población | Definición | Hecho | Uso |
|---|---|---|---|
| Actividad | OC con estado Aceptada o Recepcion Conforme y envío en el período | `fct_oc*` | Órdenes, actores activos, recurrencia |
| Monetaria | Actividad con `motivo_exclusion = 'incluida'` | `fct_oc*` | Neto, distribución, cuotas por neto |
| Participación | Solicitudes respondidas con identificación completa | `fct_cot_*` | Intensidad competitiva |
| Selección | Solicitudes con selección coherente | `fct_cot_solicitud` | Tasa de selección |
| Vinculación | Selección con OC única confirmada en la ventana, en estado de actividad y con neto | `brg_solicitud_oc` | Neto vinculado, HHI comparable |

## 4. Diccionario de métricas

Aditividad: **A**, se suma en todos los cortes; **P**, se suma entre meses, regiones, mecanismos y organismos, pero no entre clases ni productos; **N**, no aditiva, se recalcula desde el grano.

| Métrica | Fórmula | Población y grano | Ad. |
|---|---|---|---|
| Neto observado (CLP nominales) | Σ `totalLineaNeto` de las líneas del corte | Monetaria · línea | A |
| Órdenes de actividad | Recuento distinto de OC | Actividad · OC × clase | P |
| Órdenes monetarias | Recuento distinto de OC incluidas | Monetaria · OC × clase | P |
| Cobertura de órdenes | Órdenes monetarias / órdenes de actividad | Mismo corte | N |
| Cobertura neta | Neto retenido / neto CLP observable antes de conciliar | Definición del piloto | N |
| Compradores y proveedores activos | Recuento distinto de organismos o proveedores | Actividad | N |
| Ticket por orden: media, P10–P99, RIC | Sobre el neto de cada OC × clase. Percentil lineal en (n − 1)p | Monetaria · OC × clase | N |
| Cuota de actor i | Neto de i / neto del corte. Variante por órdenes | Monetaria o actividad | N |
| HHI | 10.000 Σ sᵢ². Va de 10.000 / n a 10.000 | Ídem | N |
| CRk | Suma de las k mayores cuotas, si hay al menos k actores | Ídem | N |
| Rango de influencia del HHI | Mínimo y máximo de 10.000 (S − 2ax + x²) / (T − x)² al retirar cada orden | Monetaria | N |
| Participación por mecanismo | Neto del canal / neto de la clase | Monetaria | N |
| Recurrencia de compradores | Compradores con OC en ≥ 2 meses / compradores activos | Actividad · comprador × clase | N |
| Racha máxima | Mayor número de meses consecutivos con OC | Actividad | N |
| Cuota del proveedor líder del comprador | Neto del principal proveedor / neto del comprador en la clase | Monetaria | N |
| Neto por región | Σ neto por región registrada en la OC | Monetaria | A |
| Participantes por solicitud | Proveedores distintos por solicitud. Mediana, RIC y fracción con uno | Participación | N |
| HHI de participación | Cuota = participaciones de i / participaciones totales | Participación | N |
| Tasa de selección coherente | Coherentes / solicitudes | Selección | N |
| Tasa de confirmación | Confirmadas / coherentes | Vinculación | N |
| Neto vinculado | Σ neto de líneas del producto en OC confirmadas | Vinculación | A |
| Demanda AG anual | Σ neto AG del producto enviado en 2025, sin exigir enlace | Monetaria · OC × producto | A |
| Exclusiones por motivo | OC y neto nativo por primer motivo | Actividad | A |

**Reglas de lectura.** Una suma vacía es un dato ausente y no cero (`NULL` en SQL). Toda métrica se muestra con su n. El neto vinculado y la demanda AG anual no se suman entre sí.

## 5. Plan de generalización

### Universo y niveles de publicación

En 2025 hay 1.981 clases con actividad, verificadas con el catálogo en la base DuckDB de prueba. El nivel de publicación se calcula **por métrica, clase y corte**. Los requisitos están pendientes de aprobación y se fundamentan en [umbrales_publicacion.md](umbrales_publicacion.md):

- Los totales se publican siempre, junto a su n.
- La mediana y el RIC se publican desde 50 OC monetarias.
- Las colas exigen al menos 5 OC más allá del percentil.
- El HHI se publica siempre con su rango de influencia y se etiqueta como estable si ese rango no supera el 20 % del índice.
- La cobertura funciona como advertencia, no como filtro.

La propuesta preliminar anterior, con 100 OC para habilitar el HHI, se descartó porque el tamaño no garantiza que el HHI sea estable.

### Qué se generaliza y qué no

| Indicador | Generalización |
|---|---|
| Tamaño, órdenes, actores, mensual, mecanismos | Automática para todas las clases, con n y cobertura |
| Distribución de montos | Según el mínimo de OC de cada percentil. Se marcan las clases con cobertura neta baja o no evaluable |
| Concentración y cuotas | Con al menos 2 actores con peso positivo, siempre con su rango de influencia. La etiqueta de estabilidad se evalúa de nuevo dentro de cada corte |
| Región | Automática por región de la unidad registrada en la OC, con la marca de unidades multirregión |
| Códigos locales de nueve dígitos (Obras, Consultoría) | Se incluyen y se etiquetan como clase local del catálogo |
| Accesibilidad | **No se generaliza.** Solo tóner y catering |
| Convenio Marco sin clasificar | Población separada `SIN_CLASIFICAR_CM`. Aparece en los totales nacionales y en Calidad, nunca repartida entre clases |

Advertencia global de cobertura: los totales por clase excluyen el neto CM sin clasificar (559,63 mil millones de CLP, 3,89 % del neto conciliado nacional). Las clases que el Estado compra habitualmente por Convenio Marco pueden quedar subrepresentadas, sin que hoy se pueda medir cuánto.

## 6. Integración de Commercial Accessibility

- Las tablas del piloto (`anual`, `mes`, `region`, `organismo`, `unidad`, `intensidad`, `cohortes` y `comparacion_hhi`) entran como fuentes de dbt. Solo se conforman sus claves: producto, organismo, región y mes de publicación.
- La vista de un producto une su contexto de mercado (OC, todos los mecanismos) con su accesibilidad (COT, AG) mediante `dim_producto` y `dim_organismo`, sin mezclar poblaciones.
- **Ausencia frente a cero.** Cada producto y familia de métricas tiene un estado en `mart_disponibilidad_metricas`:

| Estado | Significado | Valor mostrado |
|---|---|---|
| `fuera_de_alcance` | El producto no se analizó | «Sin cobertura», sin número |
| `sin_eventos` | Se analizó y no hubo casos en el corte | 0 con su n |
| `soporte_insuficiente` | Hubo casos bajo el umbral | Recuento sin tasas |
| `disponible` | Cumple los requisitos | Métrica con n |

En los marts, una métrica fuera de alcance es `NULL` y nunca 0. El dashboard muestra la etiqueta de estado en lugar del gráfico.

## 7. Data marts

| Mart | Grano | Vista | ¿Se publica? |
|---|---|---|---|
| `mart_mercado_clase_mes` | Clase × mes × mecanismo × región | 1 | Sí (aditivas) |
| `mart_mercado_clase` | Clase × corte (anual, mes, región o mecanismo) | 1, 3 | Sí. Incluye nivel de publicación |
| `mart_mercado_producto` | Producto × año | 1 | Sí |
| `mart_compradores_clase` | Clase × organismo (y unidad) | 2 | Sí |
| `mart_competencia_clase` | Clase × corte con HHI, CRk e influencia. Distribución de proveedores por número de OC y meses | 3 | Sí, sin identificadores |
| `mart_accesibilidad_producto` | Producto × población × corte | 4 | Sí |
| `mart_accesibilidad_organismo` | Producto × organismo | 2, 4 | Sí |
| `mart_calidad_cobertura` | Mecanismo × mes × motivo, más clases sin clasificar | 5 | Sí |
| `mart_disponibilidad_metricas` | Producto o clase × familia de métricas | Todas | Sí |
| `fct_*`, `dim_proveedor` | Transaccional | — | **No** |

Las métricas no aditivas se precalculan solo para cortes de una dimensión (anual, mes, región, mecanismo u organismo). Restringir los cortes también tiene sentido metodológico, porque combinar varias dimensiones deja celdas con muy poco soporte para un HHI. Publicar agregados y no hechos transaccionales mantiene la regla de privacidad de los pilotos.

## 8. Diseño funcional del dashboard

**Herramienta.** La elección entre Evidence, Streamlit u otras alternativas se posterga hasta terminar la capa analítica. Los marts se diseñan independientes de la herramienta.

**Navegación.** Tiene una barra lateral con las cinco vistas, más una ficha por clase y por organismo a la que se llega desde las tablas. Los filtros globales se conservan en la URL.

| Filtro | 1. Mercado | 2. Compradores | 3. Competencia | 4. Accesibilidad | 5. Calidad |
|---|---|---|---|---|---|
| Año y mes | ✓ | ✓ | ✓ (un corte) | ✓ (mes de publicación) | ✓ |
| Clase y producto | ✓ | ✓ | ✓ | Solo tóner y catering | ✓ |
| Región | ✓ | ✓ | ✓ (un corte) | ✓ (directorio) | ✓ |
| Organismo y unidad | ✓ | ✓ | — | ✓ | — |
| Mecanismo | ✓ | ✓ | ✓ (un corte) | Fijo en AG | ✓ |

| Vista | Preguntas de negocio | Contenido |
|---|---|---|
| **1. Market Overview** | ¿Qué clases mueven más neto y más órdenes? ¿Cómo evolucionan? ¿Por qué mecanismo se compran? ¿Cuál es el pedido típico? | KPI de neto, órdenes y actores con n y cobertura. Ranking de clases, serie mensual, mezcla de mecanismos, mapa o barras por región y distribución P25–P75 |
| **2. Buyer Intelligence** | ¿Qué organismos compran esta clase, con qué frecuencia y regularidad? ¿Dependen de un proveedor? | Tabla de organismos con neto, OC, meses activos, racha y cuota del proveedor líder. Ficha por organismo |
| **3. Competitive Intelligence** | ¿Qué tan concentrada está la oferta? ¿Cuántos proveedores venden de forma recurrente? | HHI y CRk con rango de influencia, curva de cuota acumulada y distribución de proveedores por OC y meses. Sin nombres |
| **4. Commercial Accessibility** | ¿Cuántos competidores enfrenta una solicitud típica? ¿Dónde hay menos competencia? ¿Cuánto se convierte en OC? | Mediana y RIC de participantes, fracción con un participante, embudo selección → confirmación → neto, y cortes por mes, región y organismo |
| **5. Data Quality & Methodology** | ¿Cuánto del mercado se observa? ¿Qué se excluye y por qué? | Exclusiones por motivo, CM sin clasificar, cobertura por mecanismo, niveles de publicación, versiones de fuentes y enlaces al método |

Cada gráfico incluye población, n, período y una nota breve de interpretación. Ejemplo: «HHI de proveedores por neto; no es un umbral regulatorio».

## 9. Estrategia de pruebas y reconciliación

1. **Pruebas genéricas de dbt.** `unique` y `not_null` en la clave de cada grano (OC; OC × clase; solicitud × proveedor), `relationships` hacia cada dimensión y `accepted_values` para motivo, canal, estado y región.
2. **Invariantes (pruebas singulares).** Cabecera única por OC, mes de envío igual al del archivo, neto por clase igual al neto de las líneas clasificadas, Σ clases + `SIN_CLASIFICAR_CM` igual al neto nacional, cierre de cuotas en 1, HHI dentro de [10.000 / n, 10.000] y la cadena valorizadas ≤ activas ≤ confirmadas ≤ coherentes ≤ solicitudes.
3. **Regresión contra los pilotos.** Se congelan como *seeds* en CSV solo los agregados sin identificadores: segmentos, mensual, mecanismos, productos, cobertura nacional y negativas de segmentación, y anual, mes y comparación HHI de accesibilidad. Los recuentos y netos deben coincidir de forma exacta en decimal, y las estadísticas en coma flotante con una tolerancia relativa de 10⁻¹⁰. Se usa CSV porque dbt lo exige para las *seeds*, y además estos archivos son pequeños y se revisan con facilidad en un diff.
4. **Equivalencia de conversión.** Se verificó en la etapa 0 sobre todos los valores distintos de 2025, sin diferencias. `tests/warehouse/test_macros.py` mantiene los casos límite.
5. **Verificación independiente fuera de los pilotos.** Se recalcularán con Python, desde los Parquet originales, órdenes, neto, actores y HHI de una muestra estratificada de clases por tamaño. Así se valida la generalización y no solo las dos clases conocidas.
6. **Verificadores existentes.** `segmentacion.verificar` y `accesibilidad.verificar` se mantienen como contraste de los pilotos.

## 10. Roadmap hasta el MVP

| Etapa | Entregable | Criterio de salida |
|---|---|---|
| 0. Prueba de concepto · **realizada** | DuckDB y dbt en entornos aislados con versiones fijadas | Compatibilidad, equivalencia decimal, reconciliación exacta con el piloto y consumo medido. Se recomienda trabajar con 1 GB de memoria |
| 1. Staging e intermediate de OC · **realizada** | `int_oc__cabeceras`, `int_oc__orden_clase` y *seeds* | Regresión exacta en 44103100 y 90101600, y cobertura nacional igual al piloto |
| 2. Core y generalización · **realizada** | Hechos, dimensiones, niveles de publicación y marts de mercado, compradores y competencia | Verificación independiente de la muestra de clases |
| 3. Accesibilidad · **realizada** | Fuentes, conformación y disponibilidad de métricas | Regresión de anual, mes y comparación HHI |
| 4. Dashboard | Cinco vistas sobre los marts publicables | Revisión de cada pregunta de negocio y de las notas de interpretación |
| 5. Publicación | README de reproducción, documentación de dbt con linaje y sitio publicado | Reproducción desde cero con los comandos documentados |

Fuera del MVP: 2026, pronósticos, aprendizaje automático, *scoring*, nuevas descargas masivas, accesibilidad para otros productos y correspondencia histórica de Convenio Marco.

## 11. Decisiones pendientes

1. Percentiles de cola y marca «pocas observaciones» ([umbrales](umbrales_publicacion.md#4-estado-de-las-decisiones)).
2. La vista de vendedores TI permite consultar denominaciones empresariales publicadas o corroboradas mediante evidencia identificada. Los proveedores restantes mantienen su alias HMAC.
3. Herramienta del dashboard (etapa 4).
