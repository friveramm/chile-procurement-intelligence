# Método y reproducción del piloto de segmentación

[Resultados comerciales](piloto_segmentacion_2025.md) · [Diagnóstico previo](segmentacion_de_mercado.md) · [Fuentes y condiciones de uso](data_sources.md)

## Reproducción local

Se usa el entorno del [README](../README.md), Python 3.14 y PyArrow 24.0.0. SQLite y las demás bibliotecas proceden de Python. Desde la raíz se necesitan los doce Parquet de órdenes de 2025 en `data/raw/chilecompra/ordenes_de_compra/` y estos archivos originales en `data/raw/chilecompra/referencias/2026-12-12/`:

- [hist_OC_erroneas.csv](https://transparenciachc.blob.core.windows.net/oc-da/hist_OC_erroneas.csv) y [hist_moneda_H_vs_I.csv](https://transparenciachc.blob.core.windows.net/oc-da/hist_moneda_H_vs_I.csv). Los SHA-256 y los ETag mensuales se contrastaron con el [EDA](eda_ordenes_de_compra_2025.md).
- [Listado_rubros_ONU.xlsx](https://transparenciachc.blob.core.windows.net/oc-da/Listado_rubros_ONU.xlsx). Se conservó la copia oficial usada en el diagnóstico. La lectura exige SHA-256 `549513de3defc0c67d0643552f33a9d452cf20c24f7bb86b41ca3049ee003c0c`. Una versión diferente requiere revisar la jerarquía y registrar el nuevo corte antes de comparar.

Las URL pueden cambiar de contenido. Para replicar el corte exacto deben coincidir las versiones. Los comandos trabajan sin red y regeneran solamente las salidas analíticas y figuras correspondientes.

~~~bash
.venv/bin/python -m unittest tests.segmentacion.test_metricas
.venv/bin/python -m chile_procurement.analysis.segmentacion
.venv/bin/python -m chile_procurement.analysis.segmentacion.verificar
.venv/bin/python -m chile_procurement.analysis.segmentacion.figuras
~~~

Para procesar otra selección se puede usar, por ejemplo, `.venv/bin/python -m chile_procurement.analysis.segmentacion --clases 44103100`. La salida se separa en una subcarpeta por selección. El verificador, las figuras y el informe interpretativo corresponden al piloto predeterminado. La interpretación escrita requiere revisión si cambia el corte.

## Del registro al indicador

1. **Población de actividad.** [base.py](../src/chile_procurement/analysis/segmentacion/base.py) reutiliza estados, fechas, normalización, referencias y validación de importe del EDA. La fecha de envío debe pertenecer al mes leído. Se exige código de orden único entre meses, par orden–ítem único y cabecera consistente dentro de cada orden. Se conservan los estados observados Aceptada y Recepcion Conforme. El estado pudo cambiar después del envío.
2. **Clasificación.** Se exige una fila por producto en el catálogo y una jerarquía inequívoca por clase seleccionada. Se busca el código exacto de texto, incluidos códigos locales de nueve dígitos, y se contrasta con `codigoCategoria`. Una consulta al diccionario devuelve como máximo una categoría por línea. Las líneas sin coincidencia quedan en los controles nacionales sin clasificar. No se usan nombres para imputar categorías. El catálogo del corte podría diferir del vigente al enviar la orden.
3. **Población monetaria.** Se aplican a la orden completa, en secuencia, las listas por ID o código, validez positiva de `MontoTotalOC_PesosChilenos`, coincidencia de moneda de todas las líneas con cabecera, moneda CLP, netos completos, conciliación y ausencia de negativos. Se exige `|Σ totalLineaNeto − TotalNetoOC| ≤ 1 CLP` sin redondear líneas. Se interpreta coma decimal y notación científica con Decimal de 50 dígitos. Las exclusiones se atribuyen al primer motivo. Los negativos también se cuentan de manera independiente. No se reparte ningún impuesto, descuento, cargo ni saldo de cabecera.
4. **Unidad analítica.** Para cada orden elegible se suman solo los netos publicados de sus líneas de la clase. En actividad, cada par orden–clase aparece una vez incluso si no aporta al neto. Comprador y proveedor se identifican por `CodigoOrganismoPublico` y `CodigoProveedor`. Un organismo puede reunir múltiples unidades y un grupo económico puede usar varios registros. Las etiquetas de organismo son las más frecuentes por línea del piloto. Se conservan los nombres truncados.
5. **Canal.** Se usa `CodigoAbreviadoTipoOC`, con AG para Compra Ágil, TD para ficha de trato directo, CC para Compra Coordinada y CM para Convenio Marco. Se conserva CT como código. SE significa Sin emisión automática y se desagrega por `ProcedenciaOC` en licitación pública, privada, convenio marco y otras. Se evita inferir un procedimiento concreto para las demás SE. Una OC es una transacción publicada y varias pueden venir del mismo proceso.
6. **Cobertura.** El cociente de órdenes es el número valorizado sobre el de actividad. La cobertura monetaria divide el neto retenido por los netos observables de órdenes CLP de la clase antes de exigir conciliación. El denominador incluye importes cuestionados con neto de clase completo y moneda homogénea. Excluye mezclas de monedas y valores incalculables. Es un control de retención, no una estimación del mercado perdido. En el piloto se observan 17.764 y 29.474 órdenes con neto CLP identificable, respectivamente. Las demás monedas se describen por separado en su unidad original. Los importes de celdas sin órdenes monetarias deben leerse junto a su conteo, pues una suma vacía vale cero.

## Estadística y decisiones de publicación

[metricas.py](../src/chile_procurement/analysis/segmentacion/metricas.py) calcula los siguientes indicadores:

- **Distribución.** Un valor por orden–clase monetaria. Media = suma / n. Desviación poblacional = raíz de la media de las diferencias cuadradas respecto de la media. Se describe la población observada completa. No se supone normalidad. El percentil p interpola linealmente entre las posiciones vecinas de (n − 1) × p, con p entre 0 y 1 e índice desde cero. P50 es la mediana y RIC = P75 − P25. En la distribución de compradores, cada observación es el neto anual de un organismo, con igual peso por organismo.
- **Frecuencia.** Órdenes distintas, meses con al menos una orden, mayor racha de meses consecutivos y órdenes por mes activo. La racha distingue seis meses seguidos de seis meses dispersos. Los meses de relación y las órdenes del líder se miden sobre actividad con el proveedor de mayor neto anual del comprador. En empate se elige el código menor. La cuota del líder por órdenes se calcula por separado y puede corresponder a otro proveedor.
- **Cuotas.** Para una clase y período, sᵢ = neto del actor / neto de todos los actores del mismo corte. Para frecuencia se sustituye neto por órdenes de actividad. CRk suma las k mayores cuotas de cada base, si hay k actores. La cuota del proveedor líder de un comprador usa solo el neto de ese comprador. Un proveedor sin órdenes valorizadas conserva actividad y cuota monetaria nula en el sentido de dato ausente.
- **HHI.** Se calcula 10.000 × Σ sᵢ², tanto para compras como para oferta. Al elevar al cuadrado, una cuota grande pesa más que varias pequeñas de igual suma. Con k participantes de igual cuota el resultado es 10.000 / k. El HHI anual se recalcula con las cuotas del año. Promediar los índices mensuales perdería los cambios de composición. No se aplican umbrales regulatorios.
- **Influencia.** Se retira cada orden valorizada de una en una y se recalculan denominadores. Si T es el total, S la suma de cuadrados de los montos de actores, a el monto del actor afectado y x la orden retirada, el nuevo HHI es 10.000 × (S − 2ax + x²) / (T − x)². El intervalo entre mínimo y máximo mide sensibilidad observada. No es un intervalo de confianza. Se contrasta además sin la mayor orden, sin las cinco mayores y sin órdenes con pares cantidad–precio incompletos o diferencias superiores a 1 CLP dentro de la clase. Son escenarios de diagnóstico, sin recorte de la base. En sensibilidad, incluso la columna de frecuencia usa solo las órdenes monetarias del escenario.

### Propuesta para publicar concentración

1. **Validez aritmética.** Exigir denominador positivo, valores no negativos, cierre de cuotas y cobertura íntegra de códigos para el peso usado. Si queda peso sin identificar, dejar el índice sin publicar hasta evaluar límites. Nunca consolidar desconocidos en un actor. Las tablas de trabajo conservan conteos y montos sin ID. En ambas clases hay cero órdenes sin código de cada lado.
2. **Soporte mínimo interpretable.** Un único actor o una única operación permite describir el hecho. Para comparar distribuciones exigir pluralidad de actores con peso positivo y que retirar una orden deje denominador positivo. Para CRk exigir al menos k actores. Mostrar n, actores, cobertura y meses observados. Para conclusiones anuales exigir las doce particiones validadas. Una clase sin actividad en algún mes requiere distinguir ausencia observada de un archivo faltante.
3. **Comparación robusta.** Publicar una dirección comparativa solo si se conserva al retirar cualquier orden y al revisar los mayores importes. Si los intervalos se solapan, describir ambos valores y omitir la jerarquía comercial. Para las dos clases los intervalos anuales no se solapan ni en oferta ni en demanda. El alcance es exclusivamente el neto retenido de cada clase.
4. **Cobertura de mercado.** Para extrapolar al segmento completo se necesitaría acotar el valor perdido y demostrar que su concentración plausible no cambia la decisión. Con u como proporción desconocida del total y H el HHI conocido, un límite inferior conservador es (1 − u)²H. Un límite superior añade 10.000 × [2u(1 − u)s₁ + u²] si todo lo desconocido fuera del líder. Aquí u no se conoce por las líneas sin clase y las monedas pendientes. No se autoriza esa extrapolación con un porcentaje genérico de cobertura. Tampoco se propone ordenar canales de pocas operaciones con el mismo respaldo que las clases anuales.

## Tablas y auditoría

Los 14 Parquet comprimidos de `data/processed/segmentacion/2025/` quedan fuera de Git. Las cuotas son fracciones de 0 a 1. Los campos prov y comp distinguen oferta y demanda, oc y clp distinguen frecuencia y monto. Los importes mantienen la precisión decimal publicada en las sumas. Las estadísticas derivadas se presentan en punto flotante.

| Archivo sin extensión | Granularidad y contenido |
|---|---|
| jerarquia, segmentos | Una fila por clase en cada tabla. Ruta oficial, controles, demanda, distribución y concentración |
| mensual, mecanismos, productos | Clase por mes de envío, canal o producto, respectivamente |
| compradores, proveedores | Clase y actor. Cuotas, acumulada por neto, OC por mes, meses activos y rachas. Compradores incluye distribución interna y relación dominante |
| comprador_canal | Clase, organismo y canal |
| actividad_proveedores | Clase, número exacto de OC, meses y racha con frecuencia de proveedores |
| distribucion_compradores | Distribución entre compradores de los totales anuales por clase |
| cobertura | Clase, canal, moneda y primer motivo. El neto nativo solo suma las filas observables |
| cobertura_nacional, negativas | Canal nacional con líneas y neto sin clasificar, y diagnóstico nacional por moneda y motivo. Los indicadores de precio y cantidad cuentan signos negativos, y los de descuento y cargo cuentan valores distintos de cero |
| sensibilidad | Clase y escenario monetario |

Se usan alias locales consecutivos por clase para proveedores, sin nombres, RUT, direcciones, códigos originales ni identificadores de orden. Los alias no permiten enlazar clases o versiones de forma fiable. Los agregados detallados pueden permitir reidentificación por cruce, por lo que solo se comparten el informe y las figuras agregadas con atribución. Véanse las [condiciones del publicador](https://www.chilecompra.cl/terminos-y-condiciones-de-uso/).

Se verifican sumas por producto, mes, canal y actor, integridad al releer Parquet y cierre de cuotas. [verificar.py](../src/chile_procurement/analysis/segmentacion/verificar.py) vuelve a leer las órdenes por categoría publicada sin usar el mapeo del piloto. Recupera todas sus líneas, aplica los criterios por separado y compara conteos y netos exactos anuales y mensuales, mediana anual, actores, HHI por ambas bases y CR1 monetario. Para estos últimos indicadores usa SQLite en memoria y tolerancia relativa de 10⁻¹⁰ en punto flotante. Comparte con el EDA estados y lectura de referencias. Los cuatro [controles sintéticos](../src/chile_procurement/analysis/segmentacion/test_metricas.py) prueban bordes de conciliación, denominadores, influencia frente a recálculo directo y medidas descriptivas.
