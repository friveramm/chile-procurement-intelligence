# EDA de órdenes de compra de Mercado Público, 2025

Se observaron **1.834.633 órdenes aceptadas o con recepción conforme** enviadas en 2025. Sus montos utilizables sumaron **17.847,15 mil millones de CLP nominales**. El análisis describe órdenes publicadas en Mercado Público. Los pagos efectivos, la ejecución presupuestaria y las compras fuera de la plataforma quedan fuera de su cobertura.

## 1. ¿Cuánto compra el Estado?

Las 12 particiones contienen 5.141.131 filas y 1.856.011 órdenes distintas de todos los estados publicados. La población principal representa el 98,8 % de las órdenes observadas. De ella, 1.834.459 órdenes aportan al monto y 174 quedan fuera de esa suma. Se agrega una vez el monto de cabecera de cada orden elegible.

| Estado publicado | Órdenes | Población principal |
| --- | --- | --- |
| Recepcion Conforme | 1.290.427 | Sí |
| Aceptada | 544.206 | Sí |
| Enviada a proveedor | 17.889 | No |
| Cancelacion solicitada | 2.637 | No |
| En proceso | 852 | No |

## 2. ¿Qué productos y servicios compra?

Se mide la frecuencia de órdenes distintas con al menos una línea del rubro o producto. Una orden puede aparecer en varios rubros o productos. Los conteos de estas tablas no son aditivos.

| Rubro publicado | Órdenes | % de la población |
| --- | --- | --- |
| Equipamiento y suministros médicos | 336.660 | 18,4 % |
| Medicamentos y productos farmacéuticos | 108.720 | 5,9 % |
| Servicios de transporte, almacenaje y correo | 97.975 | 5,3 % |
| Equipamiento para laboratorios | 80.782 | 4,4 % |
| Servicios profesionales, administrativos y consultorías de gestión empresarial | 76.924 | 4,2 % |
| Salud, servicios sanitarios y alimentación | 65.202 | 3,6 % |
| Tecnologías de la información, telecomunicaciones y radiodifusión | 63.216 | 3,4 % |
| Artículos para estructuras, obras y construcciones | 63.206 | 3,4 % |

| Código ONU | Producto o servicio | Órdenes |
| --- | --- | --- |
| 90101603 | Servicios de catering | 23.963 |
| 78111803 | Servicios de autobuses contratados | 21.880 |
| 85122201 | Exámenes médicos | 19.632 |
| 78111808 | Arriendo de vehículos | 15.377 |
| 80141607 | Producción de eventos | 15.339 |
| 73152101 | Servicio de mantenimiento de equipo de fabricación | 12.165 |
| 80111715 | Profesionales | 11.689 |
| 50181905 | Galletas dulces o pastelitos | 11.578 |
| 78111502 | Viajes en aviones comerciales, pasajes aéreos | 11.125 |
| 44103103 | Tóner | 10.818 |

Hay 743.187 de 5.101.056 líneas (14,6 %) sin un código ONU utilizable. 188.407 órdenes (10,3 %) carecen por completo de un producto clasificado. No se asigna el valor de cabecera a cada producto o rubro.

## 3. ¿A quiénes les compra?

Se observan 73.096 códigos de proveedor distintos. Órdenes sin código de proveedor utilizable: 1. La tabla muestra los diez proveedores de mayor monto con una denominación societaria reconocible en la fuente. «Puesto general» indica su posición entre todos los proveedores ordenados por monto. 6 de los diez primeros puestos no cumplen el criterio de publicación del nombre. Sus importes sí forman parte del total. La agrupación por código no consolida grupos empresariales.

| Puesto general | Proveedor publicado | Órdenes | Mil millones CLP |
| --- | --- | --- | --- |
| 3 | DAVITA CHILE S.A. | 254 | 330,52 |
| 6 | SODEXO SOLUCIONES DE MOTIVACION CHILE S.A. | 637 | 273,62 |
| 8 | Salud y Vida S.A. | 2 | 236,33 |
| 10 | SACYR CHILE S A | 2 | 155,38 |
| 11 | COSEMAR S A | 110 | 146,16 |
| 12 | SOC ADMINISTRADORA DE CASINOS Y SERVICIOS ALISERVICE S A | 236 | 131,93 |
| 13 | ROCHE CHILE LIMITADA | 5.082 | 131,64 |
| 14 | JOHNSON Y JOHNSON DE CHILE S A | 12.353 | 118,37 |
| 15 | COPEC S.A. | 10.449 | 109,68 |
| 16 | GLAXOSMITHKLINE CHILE FARMACEUTICA LIMITADA | 1.030 | 104,80 |

## 4. ¿Qué organismos compran esos productos?

Se observan 1.164 códigos de organismo comprador. La primera tabla ordena organismos por monto de órdenes. La segunda muestra los dos compradores con más órdenes para cada producto frecuente, una señal para investigar posibles clientes.

| Entidad | Órdenes | Mil millones CLP |
| --- | --- | --- |
| JUNTA NACIONAL DE AUXILIO ESCOLAR Y BECA (7002) | 1.987 | 2.722,95 |
| CENTRAL DE ABASTECIMIENTO DEL SISTEMA NACIONAL DE SERVICIO DE SALUD (6957) | 1.463 | 1.657,45 |
| FONDO NACIONAL DE SALUD (6954) | 947 | 1.224,37 |
| SERVICIO DE REGISTRO CIVIL E IDENTIFICACION (6960) | 1.862 | 298,15 |
| MINISTERIO DE OBRAS PUBLICAS DIREC CION GRAL DE OO PP DCYF (7248) | 11.350 | 193,11 |
| SERVICIO DE SALUD METROPOLITANO SUR ORIENTE (7203) | 736 | 190,50 |
| DIRECCION DE LOGISTICA DE CARABINEROS (113812) | 34.759 | 183,61 |
| UNIVERSIDAD DE CHILE (7251) | 41.530 | 163,00 |
| DIVISION LOGISTICA DEL EJERCITO (111870) | 39.292 | 151,34 |
| I MUNICIPALIDAD DE MAIPU (93619) | 1.365 | 150,74 |

| Código ONU | Producto o servicio | Código organismo | Organismo | Órdenes del producto |
| --- | --- | --- | --- | --- |
| 90101603 | Servicios de catering | 6958 | SUBSECRETARIA DEL MINISTERIO DE EDUCACION PUBLICA | 1.914 |
| 90101603 | Servicios de catering | 7251 | UNIVERSIDAD DE CHILE | 1.532 |
| 78111803 | Servicios de autobuses contratados | 124577 | I MUNICIPALIDAD DE LAUTARO | 613 |
| 78111803 | Servicios de autobuses contratados | 1854165 | CORPORACION DE DESARROLLO SOCIAL DE BUIN | 602 |
| 85122201 | Exámenes médicos | 7410 | SERVICIO DE SALUD VALDIVIA HOSPITAL BASE | 2.076 |
| 85122201 | Exámenes médicos | 7260 | SERVICIO DE SALUD DEL MAULE HOSPITAL DE TALCA | 833 |
| 78111808 | Arriendo de vehículos | 6924 | CORP NACIONAL FORESTAL | 906 |
| 78111808 | Arriendo de vehículos | 87388 | I MUNICIPALIDAD DE PUENTE ALTO | 605 |
| 80141607 | Producción de eventos | 1198788 | SUBSECRETARIA DEL MEDIO AMBIENTE | 556 |
| 80141607 | Producción de eventos | 7359 | SUBSECRETARÍA DE LAS CULTURAS Y LAS ARTES | 528 |
| 73152101 | Servicio de mantenimiento de equipo de fabricación | 1379869 | HOSPITAL CLINICO METROPOLITANO EL CARMEN DOCTOR LUIS VALENTIN FERRADA | 994 |
| 73152101 | Servicio de mantenimiento de equipo de fabricación | 6936 | HOSPITAL DR GUSTAVO FRICKE DE VINA DEL MAR | 549 |
| 80111715 | Profesionales | 7046 | HOSPITAL DOCTOR HERNAN HENRIQUEZ ARAVENA | 1.146 |
| 80111715 | Profesionales | 7383 | SERVICIO SALUD OCCIDENTE HOSPITAL DR FELIX BULNES CERDA | 755 |
| 50181905 | Galletas dulces o pastelitos | 111870 | DIVISION LOGISTICA DEL EJERCITO | 331 |
| 50181905 | Galletas dulces o pastelitos | 117179 | ILUSTRE MUNICIPALIDAD DE PICHILEMU | 254 |
| 78111502 | Viajes en aviones comerciales, pasajes aéreos | 7104 | SERVICIO SALUD DEL RELONCAVI | 1.206 |
| 78111502 | Viajes en aviones comerciales, pasajes aéreos | 7251 | UNIVERSIDAD DE CHILE | 795 |
| 44103103 | Tóner | 111870 | DIVISION LOGISTICA DEL EJERCITO | 345 |
| 44103103 | Tóner | 7251 | UNIVERSIDAD DE CHILE | 323 |

## 5. ¿Cómo evoluciona a través del tiempo?

El mayor número de órdenes fue en 2025-10 (168.576) y el menor en 2025-02 (124.702). El mayor monto se observó en 2025-02 (2.496,92 mil millones CLP). Un año permite describir el comportamiento mensual. Para estimar crecimiento interanual o estacionalidad hacen falta períodos comparables.

| Mes de envío | Órdenes | Órdenes con monto utilizable | Mil millones CLP |
| --- | --- | --- | --- |
| 2025-01 | 137.690 | 137.672 | 2.290,89 |
| 2025-02 | 124.702 | 124.692 | 2.496,92 |
| 2025-03 | 147.305 | 147.295 | 1.932,61 |
| 2025-04 | 160.038 | 160.021 | 1.464,99 |
| 2025-05 | 155.085 | 155.073 | 1.216,61 |
| 2025-06 | 153.570 | 153.559 | 1.360,11 |
| 2025-07 | 162.373 | 162.350 | 1.211,81 |
| 2025-08 | 157.637 | 157.623 | 1.218,87 |
| 2025-09 | 148.287 | 148.271 | 1.121,31 |
| 2025-10 | 168.576 | 168.557 | 1.172,87 |
| 2025-11 | 166.290 | 166.283 | 1.030,26 |
| 2025-12 | 153.080 | 153.063 | 1.329,91 |

## Metodología y controles

- **Población.** Órdenes enviadas en 2025 con estado observado en el extracto «Aceptada» o «Recepcion Conforme». El estado puede haberse actualizado después del envío. Los demás estados se muestran en el inventario de cobertura.
- **Granularidad.** Se verificó la fecha de envío contra la partición, la unicidad del código de orden entre meses y del par orden–ítem a nivel línea, y la consistencia de los campos de cabecera usados. Para compradores y proveedores se agrupa por código. Se muestra la etiqueta publicada más frecuente por línea. En proveedores se elige entre las etiquetas que terminan en un sufijo societario reconocible.
- **Monto.** Se usa el campo publicado MontoTotalOC_PesosChilenos. Se interpreta coma decimal y notación científica con aritmética decimal y se redondea por orden a dos decimales. 20.466 órdenes valorizadas tienen una moneda o unidad de origen distinta de CLP. Se usa la conversión del publicador, sin recalcular tipos de cambio.
- **Exclusiones monetarias.** Se cotejan ID y código con las listas de ChileCompra del 12 de diciembre de 2026. Coinciden 29 órdenes con la primera lista y 157 con la segunda. La coincidencia por una sola de las claves afecta a 0 y 0 órdenes, respectivamente. La unión excluye 173 órdenes del monto. Exclusiones adicionales por monto no positivo o no interpretable: 1. Los conteos de actividad las conservan.
- **Sensibilidad.** Las cinco órdenes de mayor monto utilizable representan el 8,0 % del total. No se aplicó un recorte adicional por importe. El total responde a los criterios de este EDA y puede diferir del publicado por ChileCompra.
- **Reconciliación.** Los totales mensuales concilian con los agrupados por comprador y por proveedor. Los importes de las tablas se muestran redondeados a dos decimales en miles de millones de CLP, por lo que sumarlos puede introducir diferencias de redondeo.

Fuentes: [descargas masivas de órdenes](https://datos-abiertos.chilecompra.cl/descargas/ordenes-y-licitaciones), [listas complementarias](https://datos-abiertos.chilecompra.cl/descargas/complementos), [cifras oficiales de referencia](https://www.chilecompra.cl/estadisticas-mercado-publico/) e [inventario local](data_sources.md).

### Reproducción

Desde la raíz del repositorio, con los Parquet y las referencias locales:

~~~bash
.venv/bin/python -m chile_procurement.analysis.eda_ordenes_de_compra_2025
~~~

| Partición de órdenes | ETag del ZIP de origen |
| --- | --- |
| 2025-01 | 0x8DF14CA8C947A56 |
| 2025-02 | 0x8DF14CA3B3D10F1 |
| 2025-03 | 0x8DF14C9ED29369D |
| 2025-04 | 0x8DF14C9917A92E2 |
| 2025-05 | 0x8DF14C92CC77ED3 |
| 2025-06 | 0x8DF14C8CCFF8B52 |
| 2025-07 | 0x8DF1EE0D769F235 |
| 2025-08 | 0x8DF373C5D826CBB |
| 2025-09 | 0x8DF4EDDBB04736C |
| 2025-10 | 0x8DF58413DA3DCD4 |
| 2025-11 | 0x8DF584032CCE5F9 |
| 2025-12 | 0x8DF583F2532D431 |

| Referencia local | SHA-256 del CSV |
| --- | --- |
| hist_OC_erroneas.csv | bb6617df479b7bec791357418f04d19b8847c8ea706ca7fca43752593774d02c |
| hist_moneda_H_vs_I.csv | c54f471d80764c849f245c12d23f847a7fc2d030bcbc0a0394645427dbe6e7da |
