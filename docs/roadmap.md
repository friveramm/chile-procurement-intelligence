# Hoja de ruta

## Alcance del MVP

La prioridad acordada es **entender las compras de TI por tipo de entidad pública**. El [análisis de 2025](demanda_ti_por_tipo_2025.md) compara productos, montos, meses, regiones y comunas con una primera clasificación institucional. El [dashboard local de 2025](dashboard_ti_2025.md) permite navegar al detalle de órdenes, comparar tipos y observar la cobertura. El siguiente hito es revisar con el usuario los resultados de la clasificación ampliada y ampliar la evidencia de los grupos definidos por sector antes de incorporar meses comparables de 2026.

El MVP se limita a [TI institucional](business_understanding.md#alcance-del-estudio-ti) en 2025, el primer año calendario completo del inventario local. Incluye software, servicios TI, hardware y redes mediante clases completas y una excepción por producto. Los meses cerrados comparables de 2026 podrán usarse después de validar consistencia. Las alertas en vivo, el gasto público total, la comparación de precios, los pronósticos y los modelos de adjudicación quedan fuera del MVP.

## Etapas y criterios de avance

| Etapa | Trabajo | Evidencia requerida |
| --- | --- | --- |
| 1. Comprensión del negocio y descubrimiento de datos | Delimitar la decisión, inventariar las fuentes, probar el acceso con consultas acotadas y leer partes del inventario local. | Los [objetivos de negocio](business_understanding.md) y el [inventario de fuentes](data_sources.md) distinguen observación, documentación oficial y pendientes. |
| 2. Definición de la población y la categoría | Elegir juntos un producto o servicio. Mapear la categoría, revisar ejemplos y acordar qué estados y fecha definen una compra observada. | Definición escrita, mapeo revisado y distribución por estado y mes. Acordar qué hacer con registros sin categoría o de clasificación ambigua. |
| 3. Validación analítica local | Leer las columnas necesarias por mes. Verificar claves dentro y entre meses, jerarquía de comprador, fecha, valores faltantes y centinela, cardinalidad y filas con errores. Recalcular conteos por un método independiente. | Una clasificación de compradores se puede reconstruir desde las filas y versiones de origen. Quedan registradas las pérdidas, exclusiones y diferencias con los indicadores del publicador. |
| 4. Entrega del MVP | Presentar órdenes, entidades activas y monto por tipo institucional, producto, mes, región y comuna. Mostrar cobertura monetaria y territorial. | El usuario puede comparar dos tipos de entidad para un producto y reproducir el resultado desde las órdenes del corte. |
| 5. Extensiones evaluadas por separado | Considerar concentración, crecimiento interanual, cotizaciones, planes de compra y consultas en vivo. Estudiar aparte precios, pronósticos y adjudicación. | Cada extensión tiene una decisión concreta, fuente accesible, población definida y método verificable. |

## Factibilidad y decisiones metodológicas

- **Costo y espacio.** El inventario local ocupa aproximadamente 2,19 GB. La fase de conteos puede trabajar por mes, leyendo solo las columnas relevantes de los Parquet con el entorno existente. No necesita nuevos datos masivos ni credenciales.
- **Granularidad.** Las cabeceras son la unidad para conteos y montos de orden. Las líneas sirven para categorías y las ofertas para participación. Antes de cualquier unión hay que medir claves repetidas y no coincidentes en ambos lados para prevenir multiplicaciones de filas.
- **Reproducibilidad.** Registrar archivo, mes, fecha de corte, URL, ETag y hash del ZIP. Conservar las fuentes en su ubicación local y versionar documentación y definiciones. Las fichas y reportes que cubren operaciones ya observadas sirven para contrastar, no para sumar observaciones.
- **Sesgos y cambios.** Informar filas con errores, categorías desconocidas y cobertura por mecanismo. Separar la ubicación administrativa del destino de entrega. Los cambios de reglas o de cobertura pueden producir saltos sin un cambio equivalente en la demanda.
- **Alcance de esta fase.** Se entrega documentación y evidencia diagnóstica. El flujo de ingesta existente sigue siendo el punto de partida para fases posteriores.

## Decisiones para trabajar juntos

1. Validar una taxonomía de tipos de entidad que distinga universidades, ministerios, municipalidades y demás grupos relevantes, con evidencia aplicable a 2025.
2. Elegir un código de producto para verificar los cruces entre tipos, meses y territorios. Comparar el resultado con el total de su clase.
3. Mostrar frecuencia, monto y entidades activas con denominadores consistentes. Mantener visibles los casos de clasificación o comuna pendiente.
4. Conciliar el total anual y los doce meses del corte con los datos de origen y documentar los límites monetarios y geográficos.
