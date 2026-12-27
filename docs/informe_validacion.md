# Informe de validación y rendimiento de la capa analítica

[Capa analítica](capa_analitica.md) · [Diccionario de datos](diccionario_datos.md) · [Pilotos: segmentación](piloto_segmentacion_2025.md) y [accesibilidad](piloto_accesibilidad_2025.md)

Mediciones del 13-12-2026 sobre las OC de 2025, con DuckDB 2.0.1, dbt-core 1.12.7 y dbt-duckdb 1.11.1, en un equipo Linux con 7 GiB de RAM y unos 2 GiB libres. DuckDB se configuró con `memory_limit = 1GB` y 2 hilos. Ningún resultado se validó solo con la implementación que lo produce.

La ampliación TI del 27-12-2026 pasó 166 nodos de dbt y conserva las cifras nacionales del corte inicial. La [validación del dashboard](dashboard_ti_2025.md#validación) documenta las pruebas y comparaciones adicionales. Las mediciones siguientes corresponden al corte de validación original.

## 1. Resumen

| Verificación | Implementación de referencia | Resultado |
|---|---|---|
| Pruebas dbt (claves, relaciones, valores aceptados e invariantes) | Declarativa | 141 de 141 nodos en PASS: 48 modelos, 12 seeds, 80 pruebas y 1 hook |
| Regresión con el piloto de segmentación | Python, `Decimal` de 50 dígitos | 1.594 de 1.594 comparaciones coinciden |
| Regresión con el piloto de accesibilidad | Python | 4.860 de 4.860 comparaciones coinciden |
| Demanda AG por producto y organismo | Python (piloto de accesibilidad) | 1.456 de 1.456 organismos coinciden |
| Filtros combinados | Python independiente desde los Parquet originales | 44 de 44 combinaciones coinciden en 29 métricas cada una |
| Conversión decimal | `number()` y `cents()` de Python | 0 diferencias en 2.460.259 valores distintos |
| Funciones escalares SQL | Funciones Python de los pilotos | 3 de 3 pruebas unitarias |
| Reproducibilidad | Segunda construcción completa | 45 de 45 tablas reproducibles |
| Privacidad | Revisión de todas las columnas del modelo | Sin código, RUT ni nombre de proveedores |

## 2. Integridad y uniones

Las pruebas singulares de [dbt/tests/](../dbt/tests/) verifican que:

- **No se pierden ni se multiplican líneas.** Las 5.141.131 líneas de la fuente se conservan en staging, en las líneas intermedias y en la suma de líneas de `fct_oc`, `fct_oc_clase` y `fct_oc_producto`.
- **El neto cierra en DECIMAL exacto** entre líneas, OC, OC × clase, OC × producto y la cobertura nacional.
- **Las claves son únicas** en cada grano: OC; OC × clase; OC × producto; solicitud × producto; solicitud × proveedor; y las combinaciones de cada mart.
- **Las relaciones existen:** cada clave de los hechos está en su dimensión (mes, región, canal, organismo, unidad, clase, producto y proveedor).
- **La jerarquía es válida:** cada unidad de compra pertenece a un único organismo en las OC del año.
- **Las cabeceras son coherentes:** una variante por OC, un archivo mensual, ítems únicos, fecha de envío en el mes del archivo y categoría publicada igual al catálogo en la población de actividad.
- **Los indicadores son válidos:** el HHI está en [10.000 / actores, 10.000], no se calcula con peso sin identificar, CRk aparece solo con k actores y se cumple CR1 ≤ CR5 ≤ CR10 ≤ 1. Las poblaciones de accesibilidad están encadenadas: valorizadas ≤ activas ≤ confirmadas ≤ coherentes ≤ solicitudes.
- **Los alias coinciden entre pipelines:** el alias del RUT de cada OC es igual en el modelo y en el piloto de accesibilidad.

## 3. Regresión con los pilotos

Los agregados de los pilotos se congelaron como seeds en [dbt/seeds/regresion/](../dbt/seeds/regresion/). Las auditorías persisten cada comparación en `auditoria.*` con `valor_piloto`, `valor_modelo`, `diferencia_relativa` y `resultado`. Los netos se comparan en DECIMAL de forma exacta y las métricas en coma flotante, con tolerancia relativa de 10⁻¹⁰.

- **Segmentación:** se reproduce exactamente el conjunto de 1.594 comparaciones de la prueba de concepto.
  - Corte anual: 100.
  - Mensual: 864.
  - Por canal: 558.
  - Por producto: 72.
- **Accesibilidad:** la implementación SQL nueva se contrasta con el piloto Python en 4.860 comparaciones.
  - Corte anual: 162.
  - Mensual: 1.944.
  - Regional: 2.754.
  - Cubre las poblaciones `unico`, `multiple` y `total`, sin filas sin pareja.

## 4. Métricas no aditivas bajo filtros combinados

[verificar_filtros.py](../src/chile_procurement/warehouse/verificar_filtros.py) reconstruye 211.117 OC desde los Parquet originales con PyArrow y `Decimal`, sin DuckDB. Calcula las métricas con las funciones del piloto (`summary`, `coverage` y `distribution`) y normaliza la región con reglas propias, distintas de la seed.

- **Clases muestreadas:** las dos del piloto y cuatro elegidas al azar con semilla fija, una por estrato de tamaño: 30–99, 100–999, 1.000–9.999 y 10.000 o más OC monetarias.
- **Combinaciones por clase:** trimestre + región, canal + región, organismo + canal, unidad + semestre, y mes + región + canal. Por producto: región + canal y organismo + semestre.
- **Mercado completo:** junio + Región Metropolitana + Compra Ágil (17.333 OC de todas las clases) y junio + un organismo.
- **Resultado:** 44 de 44 combinaciones coinciden en recuentos, neto exacto, actores, cuotas, HHI, CRk, influencia, cobertura y percentiles. Cuatro combinaciones no tienen OC en ninguna de las dos implementaciones.

La prueba dbt `filtros_reproducen_marts` comprueba además que `metricas_mercado()` con un solo filtro reproduce la fila precalculada del mart.

**Por qué no se suman.** Ejemplos medidos con [analyses/dbeaver/03](../dbt/analyses/dbeaver/03_metricas_no_aditivas.sql):

| Métrica | Correcto (recalculado) | Agregación incorrecta |
|---|---:|---:|
| Compradores de catering en 2025 | 937 | 5.989 sumando los 12 meses |
| Mediana por OC de catering | 420.000 | 431.134 promediando medianas mensuales |
| HHI de proveedores de suministros de impresión | 309,94 | 377,10 promediando HHI mensuales |

## 5. Precisión numérica y reproducibilidad

- **Decimal.** Los montos se convierten a `DECIMAL(38,13)` y se suman en aritmética exacta. Se probaron todos los valores distintos de 2025: 667.135 de `totalLineaNeto`, 629.549 de `TotalNetoOC`, 449.387 de `precioNeto`, 25.696 de `cantidad` y 688.492 brutos. No hubo diferencias con Python.
- **Desviación estándar.** `stddev_pop` en paralelo varió hasta 9,3 × 10⁻⁸ relativo entre ejecuciones con medias grandes. Se reemplazó por un cálculo en dos pasadas (media y suma de desviaciones al cuadrado), sin cancelación.
- **Rango de influencia del HHI.** En coma flotante, `S − 2ax + x²` restaba números casi iguales. Varió hasta 4,4 × 10⁻¹⁰ entre ejecuciones y difirió del cálculo exacto en `Decimal` hasta 2,7 × 10⁻¹⁰ en la clase 91101600. Ahora numerador y denominador se calculan con enteros `HUGEINT` exactos sobre netos en cienmilésimas de peso. El resultado no depende del orden de las sumas. Cota: el neto del mercado completo es de unos 1,4 × 10¹⁸ unidades y su doble cuadrado (4 × 10³⁶) queda bajo el máximo de `HUGEINT` (1,7 × 10³⁸).
- **Reproducibilidad.** [comparar_bases.py](../src/chile_procurement/warehouse/comparar_bases.py) contrastó dos construcciones completas sucesivas. Todas las columnas no flotantes (claves, recuentos, DECIMAL, etiquetas y resultados de auditoría) son idénticas en las 45 tablas. La mayor variación de coma flotante es 7,2 × 10⁻¹⁴ relativa, en `prov_oc_hhi`. Antes de los dos cambios anteriores era 9,3 × 10⁻⁸.
- **Materialización.** Construir `int_oc__lineas` como tabla o como vista produjo resultados idénticos en todas las columnas exactas.

## 6. Rendimiento

| Construcción | Tiempo total | dbt build | Pico de memoria del proceso dbt | Base publicada |
|---|---:|---:|---:|---:|
| Líneas como vista, influencia en coma flotante | 226,5 s | 219,4 s | 1.278 MiB | 629 MiB |
| Líneas como tabla, influencia en coma flotante | 252,4 s | 244,7 s | 1.218 MiB | 1.052 MiB |
| Líneas como vista, influencia exacta (configuración final) | 288,9 s | 280,8 s | 1.229 MiB | 630 MiB |
| Segunda ejecución de la configuración final | 312,8 s | 305,4 s | 1.179 MiB | 629 MiB |

- **Pasos más lentos de la configuración final:**
  - `mart_compradores_clase`: unos 70 s, con 366.540 pares clase × organismo, cada uno con su HHI e influencia.
  - Métricas por producto y mes, y por producto y canal: 25–27 s.
  - `int_oc__cabeceras`: 22 s.
- **Costo de la precisión:** la aritmética exacta del rango de influencia y la segunda pasada de la desviación agregan unos 60 s, que se aceptan a cambio de reproducibilidad.
- **Primer intento descartado:** calcular los cuatro cortes de producto en una sola consulta (11 millones de filas) agotó 1 GB de memoria. Separar los cortes en modelos lo resolvió.
- **Memoria:** el proceso dbt usa hasta unos 1,2 GiB porque `memory_limit` solo acota la memoria administrada por DuckDB.
- **Espacio:** las tablas más grandes son `int_oc__cabeceras` (209 MiB), `fct_oc_producto` (150 MiB), `fct_oc_clase` (134 MiB) y `mart_compradores_clase` (30 MiB).
- **Verificadores:** el de filtros tarda 51 s y usa 2,1 GiB, porque reconstruye 211.117 OC como objetos Python con `Decimal`. El decimal y de auditorías tarda 4 s.

## 7. Concurrencia con DBeaver

Se usó el mismo driver JDBC de DBeaver (`org.duckdb:duckdb_jdbc` 2.0.1.0, SHA-1 verificado contra Maven Central) con el Java incluido en DBeaver 26.3.0.

| Prueba | Resultado |
|---|---|
| Conexión de solo lectura durante `construir.py` | 127 y 115 consultas sin error en dos reconstrucciones completas |
| La misma conexión después de publicar | Ve la versión anterior (sigue abierto el archivo reemplazado) |
| Conexión nueva mientras la anterior sigue abierta | Ve la versión anterior: el driver comparte la instancia abierta |
| Conexión nueva tras cerrar todas | Ve la versión publicada |
| dbt sobre el archivo publicado con un lector abierto | Falla por bloqueo de archivo, sin dañar la base |
| Conexión de lectura y escritura abierta | Bloquea a los lectores de otros procesos |
| WAL después de publicar | No queda ninguno |

El procedimiento seguro está en [capa_analitica.md](capa_analitica.md#6-dbeaver-conexión-y-procedimiento-seguro).

## 8. Reproducción de esta validación

```bash
.venv-dbt/bin/python -m chile_procurement.warehouse.construir --conservar-anterior
.venv-dbt/bin/python -m chile_procurement.warehouse.construir --conservar-anterior   # segunda ejecución
.venv-dbt/bin/python -m chile_procurement.warehouse.comparar_bases \
    data/warehouse/chile_procurement.duckdb data/warehouse/chile_procurement.anterior.duckdb
.venv-dbt/bin/python -m chile_procurement.warehouse.verificar
.venv-dbt/bin/python -m chile_procurement.warehouse.verificar_filtros
.venv-dbt/bin/python -m unittest tests.warehouse.test_funciones
.venv/bin/python -m unittest discover -s tests -t .
```
