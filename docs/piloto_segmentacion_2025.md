# Inteligencia comercial de compras públicas · Chile 2025

**Decisión comercial.** Para un proveedor que puede atender pedidos frecuentes, investigaría primero Compra Ágil en suministros de impresión y las solicitudes de catering de la Universidad de Chile. Para un operador con capacidad de prestar servicios continuos, revisaría por separado las licitaciones de alimentación hospitalaria. La primera ruta requiere validar costos de atención y entrega por pedido. La segunda exige conocer contratos vigentes y fechas de renovación. Son hipótesis de prospección.

**Alcance.** Órdenes de Mercado Público enviadas durante 2025 en Chile. Los montos son netos nominales de líneas CLP conciliadas. Describen compras observadas bajo los filtros del piloto. Quedan fuera pagos efectivos, ejecución presupuestaria, márgenes y compras que no se pueden clasificar. Fuente y corte: [ChileCompra, órdenes y licitaciones](https://datos-abiertos.chilecompra.cl/descargas/ordenes-y-licitaciones), 12 de diciembre de 2026. [Método, tablas y reproducción](metodo_segmentacion_2025.md).

## Qué se está comparando

| Indicador anual | Suministros de impresión | Comedor y banquetes |
|---|---:|---:|
| Clase oficial | 44103100 | 90101600 |
| Neto observado, millones de CLP | 21.826,95 | 65.321,70 |
| Órdenes de actividad | 17.862 | 29.482 |
| Órdenes en el neto | 17.763 | 29.452 |
| Compradores activos / con órdenes valorizadas | 972 / 972 | 937 / 937 |
| Proveedores activos / con órdenes valorizadas | 1.190 / 1.188 | 3.552 / 3.547 |
| Órdenes valorizadas sobre actividad | 99,45 % | 99,90 % |
| Neto retenido sobre CLP observable de la clase | 99,998 % | 97,80 % |

El [catálogo de ChileCompra](https://transparenciachc.blob.core.windows.net/oc-da/Listado_rubros_ONU.xlsx) confirma una sola ruta jerárquica para cada clase. Se contrastó cada código de producto con la categoría publicada.

- **Bienes.** Equipos, accesorios y suministros de oficina → Maquinarias, suministros y accesorios de oficina → **Suministros para impresora, fax y fotocopiadora**. Aparecen 19 de 20 productos. Tóner (44103103) figura en 10.818 órdenes y aporta 15.559,25 millones de CLP, el 71,28 % del neto. Cartuchos de tinta aporta otros 3.533,39 millones. Para vender solo tóner conviene dimensionar ese producto en particular. Su HHI monetario de proveedores es 424,64 frente a 309,94 en la clase.
- **Servicios.** Servicios de Viajes, alimentación, alojamiento y entretenimiento → Restaurantes y catering → **Servicios de comedor y banquetes**. Se observan los cuatro servicios. Catering (90101603) aparece en 23.963 órdenes y aporta el 61,80 % del neto. Concesionarios de casino de comida (90101604) aparece en 3.412 y aporta 20.403,74 millones, el 31,24 %. El resto corresponde a banquetes y fiestas en carpas. El HHI del catering es 260,72 y el de concesionarios 478,26. Conviene evaluar esas dos ofertas por separado antes de decidir dónde competir.

Las líneas son aditivas en dinero. Una orden con varios productos aporta una sola observación a la clase. Los conteos por producto pueden solaparse. Ninguna clase representa por sí sola todos los bienes o servicios del Estado.

## Demanda y tamaño típico del pedido

![Demanda mensual en 2025. El neto máximo se registró en junio y octubre, y las órdenes máximas en abril y noviembre.](figuras/demanda.svg)

Suministros alcanzó 1.758 órdenes en abril y 2.412,51 millones de CLP en junio. Comedor alcanzó 3.995 órdenes en noviembre y 6.971,96 millones de CLP en octubre. Para dimensionar la carga operativa interesa la frecuencia. Para estimar la exposición monetaria interesa el valor y su distribución. Los doce meses describen 2025 y no demuestran estacionalidad.

| CLP por orden dentro de la clase | Suministros | Comedor |
|---|---:|---:|
| Mínimo | 1 | 1 |
| P10 | 62.934 | 126.050 |
| P25 | 142.000 | 224.490 |
| Mediana | 382.950 | 420.000 |
| P75 | 1.100.008 | 986.700 |
| Rango intercuartílico | 958.008 | 762.210 |
| P90 | 2.851.656 | 2.521.000 |
| P95 | 4.485.247 | 5.042.017 |
| P99 | 12.388.314 | 36.466.181 |
| Máximo | 235.913.887 | 1.361.092.437 |
| Media | 1.228.787 | 2.217.904 |
| Desviación estándar poblacional | 4.327.287 | 15.643.568 |

**Lectura comercial.** Comedor mueve casi tres veces el neto anual, pero su mediana supera a la de suministros por solo 37.050 CLP. Incluso su P75 es menor. Los pedidos muy grandes elevan la media y la desviación estándar. El intervalo P25–P75 describe el centro de la distribución con menos influencia de esos extremos. Para evaluar si compensa despachar un pedido conviene contrastar ese intervalo con el costo propio de preparación y entrega. Los importes mínimos ameritan revisar especificaciones antes de usarlos como referencias de precio.

## Estructura de la oferta

![Cuota acumulada del primer proveedor al décimo. La distancia entre segmentos es mayor por frecuencia que por valor.](figuras/concentracion.svg)

| Indicador de proveedores | Suministros | Comedor |
|---|---:|---:|
| Cuota monetaria del primero / cinco / diez | 11,64 / 31,23 / 41,33 % | 7,87 / 26,52 / 39,03 % |
| Cuota por órdenes del primero / cinco / diez | 6,96 / 20,12 / 31,37 % | 1,28 / 5,13 / 8,68 % |
| HHI por neto / por órdenes | 309,94 / 155,57 | 198,94 / 21,11 |
| Proveedores con una / dos / tres órdenes | 491 / 181 / 83 | 1.504 / 538 / 278 |
| Máximo de órdenes por proveedor | 1.244 | 376 |
| Activos en un solo mes / los doce meses | 531 / 65 | 1.641 / 82 |
| Con actividad en meses consecutivos al menos una vez | 466 | 1.393 |

Las cuotas se ordenan de nuevo para cada indicador. En comedor, una oferta muy repartida por frecuencia convive con una concentración de valor mayor. La diferencia persiste al medir ambos HHI solo sobre órdenes valorizadas, comprobable en la fila base de sensibilidad. Los participantes observados son proveedores con órdenes, no todos los oferentes. Una aparición aislada puede reflejar un contrato grande, una compra puntual o el límite del año observado.

### El mecanismo cambia la lectura

| Clase y canal | OC actividad / monetarias | Millones CLP | % del neto de clase | Proveedores con OC valorizadas | HHI neto de oferta |
|---|---:|---:|---:|---:|---:|
| Suministros · Compra Ágil | 14.506 / 14.502 | 11.615,08 | 53,21 % | 1.067 | 215,41 |
| Suministros · SE de licitación pública | 3.061 / 2.967 | 9.872,01 | 45,23 % | 223 | 873,24 |
| Comedor · Compra Ágil | 18.713 / 18.707 | 15.218,25 | 23,30 % | 2.942 | 20,56 |
| Comedor · SE de licitación pública | 8.010 / 8.000 | 40.390,35 | 61,83 % | 620 | 375,15 |

Se muestran los dos canales de mayor valor de cada clase. En suministros, Compra Ágil combina más órdenes con más neto. En comedor, las órdenes de licitación pública de tipo SE concentran la mayor parte del neto con menos de la mitad de las órdenes de Compra Ágil. Una empresa pequeña debería revisar los requisitos de capacidad y las cotizaciones antes de inferir accesibilidad. Las órdenes de una misma licitación pueden repetirse durante el año.

## Quién compra y con cuántos proveedores trabaja

| Demanda | Suministros | Comedor |
|---|---:|---:|
| HHI de compradores por neto / por órdenes | 75,85 / 46,93 | 126,16 / 117,59 |
| Cuota monetaria del primero / cinco / diez | 4,83 / 13,44 / 19,73 % | 3,91 / 16,36 / 28,22 % |
| Compradores con actividad los doce meses | 102 | 123 |
| Con más de una orden y un solo proveedor observado | 20 | 46 |
| Neto anual por comprador P25 / mediana / P75, millones CLP | 1,31 / 6,65 / 22,58 | 2,63 / 12,31 / 36,60 |
| Media / P90 anual por comprador, millones CLP | 22,46 / 53,59 | 69,71 / 128,55 |

**Tres principales organismos por neto en cada clase.** La última columna indica el porcentaje del neto de ese comprador con su principal proveedor y los meses de actividad conjunta.

| Clase y organismo | Millones CLP | Cuota de clase | OC | Meses | Proveedores | Líder / meses |
|---|---:|---:|---:|---:|---:|---:|
| Suministros · Dirección de Logística de Carabineros | 1.055,06 | 4,83 % | 180 | 12 | 71 | 46,46 % / 10 |
| Suministros · CORP MUNICIPAL DE DESARROLLO SOCIAL DE A (1111614, etiqueta truncada) | 644,07 | 2,95 % | 22 | 9 | 14 | 49,30 % / 3 |
| Suministros · Municipalidad de Talca | 479,23 | 2,20 % | 219 | 12 | 59 | 21,83 % / 7 |
| Comedor · Fondo Hospital de la Dirección de Previsión de Carabineros de Chile | 2.554,98 | 3,91 % | 29 | 12 | 1 | 100 % / 12 |
| Comedor · Universidad de Chile | 2.408,25 | 3,69 % | 1.572 | 12 | 270 | 19,00 % / 11 |
| Comedor · División Logística del Ejército | 2.052,36 | 3,14 % | 185 | 12 | 16 | 70,39 % / 12 |

**Inferencia.** Dos compradores de comedor de tamaño parecido requieren estrategias distintas. El Fondo Hospital registra 29 órdenes de tipo SE procedentes de licitación pública con un único proveedor. La Universidad registra 1.222 órdenes de Compra Ágil y 270 proveedores en el conjunto de canales. Para una oferta de catering puntual revisaría primero las solicitudes de la Universidad. Para un contrato continuo investigaría la vigencia y requisitos del proceso del Fondo. Un único proveedor observado no prueba exclusividad, barreras de entrada ni preferencia futura.

En suministros, Talca registra 216 órdenes de Compra Ágil de 219. Es un candidato para contrastar compatibilidad técnica, requisitos de despacho y margen frente a Logística de Carabineros, donde el líder absorbe casi la mitad del valor. La selección final requiere conocer el catálogo y la cobertura logística del vendedor.

## Cuánto cambia la conclusión al revisar la calidad

| Prueba | Suministros | Comedor |
|---|---:|---:|
| HHI de oferta al retirar una OC por turno, mínimo–máximo | 299,80–313,47 | 177,82–201,41 |
| HHI de demanda en la misma prueba | 72,03–76,34 | 124,04–127,68 |
| HHI oferta / demanda sin la mayor OC | 313,32 / 72,19 | 177,82 / 127,06 |
| Peso de las cinco mayores | 3,70 % | 5,75 % |
| HHI oferta / demanda sin las cinco mayores | 300,05 / 72,08 | 155,87 / 127,77 |
| Mediana sin las cinco mayores, CLP | 382.720 | 420.000 |

Retirar la mayor orden puede elevar el HHI si esa orden correspondía a un proveedor distinto de quienes concentran el resto. El orden relativo entre clases se mantiene en estas pruebas. El nivel de concentración en comedor es más sensible a las órdenes grandes. La medición principal conserva los extremos.

- **Cobertura monetaria.** Suministros pierde 99 órdenes. Cuatro están listadas con monedas inconsistentes, 94 se expresan en otras unidades y una descuadra por conciliación, con 506.542 CLP de la clase. Comedor pierde ocho por moneda y 22 por descuadre. Estas últimas contienen 1.468.027.301 CLP publicados en líneas de la clase. No se incorporan como ventas válidas. En trato directo de comedor se retiene solo el 84,20 % del CLP observable, frente a 98,74 % en SE pública. El Hospital La Serena tiene 7 de 13 órdenes valorizadas. Comparar su posición exclusivamente por neto puede inducir a error.
- **Monedas.** Después de las listas, suministros deja fuera 64 órdenes USD (312.184,06 USD), 29 CLF (2.295,23 CLF) y una UTM (5,49 UTM). Comedor deja fuera cinco USD (47.301,48 USD), una CLF (286,70 CLF) y dos UTM (73,22 UTM). Son sumas de líneas en su propia unidad sin validación cambiaria. El peso en CLP queda indeterminado.
- **Negativos.** A escala nacional se encontraron 431 líneas negativas en 93 órdenes. Todas tienen descuento de línea distinto de cero, ninguna tiene cantidad o precio negativo. En CLP, 73 órdenes ya descuadran y 16 adicionales conciliadas quedan fuera por negativos (16 líneas que suman −15,50 CLP). Cuatro órdenes son CLF. Una orden de suministros ya descuadrada contiene una línea de −1 CLP en otra clase (31261500), con cantidad, precio y descuento iguales a uno. Ninguna de comedor tiene negativos. El filtro adicional por negativos retira cero órdenes conciliadas del piloto. La coincidencia con descuentos sugiere revisar cómo se registran los ajustes antes de reincorporarlos.
- **Precio por cantidad.** Hay cero discrepancias de más de 1 CLP o pares incompletos en suministros y tres en comedor entre líneas incluidas. Al retirar las tres órdenes afectadas, el neto de comedor baja 416.468,94 CLP y su HHI de oferta pasa a 198,94 redondeado. No se reemplazó ningún neto.
- **Clasificación y actores.** Ambas clases tienen códigos utilizables para todos los compradores y proveedores. A escala nacional quedan 742.749 líneas sin clase de 5.101.056, todas del tipo CM. Representan 559.632,98 millones de los 14.404.697,50 millones CLP conciliados sin negativos, el 3,89 % nacional y el 95,54 % del neto de tipo CM. Es imposible saber cuánto pertenece a estas clases. La cobertura de órdenes valorizadas se calcula después de identificar la clase. No mide exhaustividad nacional.

**Decisión pendiente.** Antes de ampliar el piloto, elegir entre validar solicitudes de Compra Ágil de tóner y catering o revisar los contratos de alimentación continua. Para comparar canales completos, la prioridad de datos es recuperar una correspondencia comprobable de Convenio Marco y revisar los descuadres de servicios. Ninguno de estos resultados identifica rentabilidad, probabilidad de adjudicación ni una conclusión regulatoria sobre competencia.
