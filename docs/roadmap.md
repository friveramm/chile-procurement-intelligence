# Hoja de ruta

## Alcance propuesto

La prioridad acordada es **elegir categorías y compradores a los que vender**. El producto inicial propuesto para una fase posterior es una tabla o informe reproducible de demanda por categoría y organismo, con cantidad de órdenes, meses activos y referencias de origen. El primer ejercicio debería partir de un producto o servicio real del proveedor y su categoría validada. Las licitaciones existentes sirven para revisar ejemplos concretos. El MVP de conteos no depende de cruzarlas con las órdenes.

Se propone 2025 porque es el primer año calendario completo del inventario local. Los meses cerrados comparables de 2026 podrán usarse después de validar consistencia. Las alertas en vivo, el gasto público total, la comparación de precios, los pronósticos y los modelos de adjudicación quedan fuera del MVP.

## Etapas y criterios de avance

| Etapa | Trabajo | Evidencia requerida |
| --- | --- | --- |
| 1. Comprensión del negocio y descubrimiento de datos | Delimitar la decisión, inventariar las fuentes, probar el acceso con consultas acotadas y leer partes del inventario local. | Los [objetivos de negocio](business_understanding.md) y el [inventario de fuentes](data_sources.md) distinguen observación, documentación oficial y pendientes. Esta es la fase actual. |
| 2. Definición de la población y la categoría | Elegir juntos un producto o servicio. Mapear la categoría, revisar ejemplos y acordar qué estados y fecha definen una compra observada. | Definición escrita, mapeo revisado y distribución por estado y mes. Acordar qué hacer con registros sin categoría o de clasificación ambigua. |
| 3. Validación analítica local | Leer las columnas necesarias por mes. Verificar claves dentro y entre meses, jerarquía de comprador, fecha, valores faltantes y centinela, cardinalidad y filas con errores. Recalcular conteos por un método independiente. | Una clasificación de compradores se puede reconstruir desde las filas y versiones de origen. Quedan registradas las pérdidas, exclusiones y diferencias con los indicadores del publicador. |
| 4. Entrega del MVP | Presentar conteos por categoría, clasificación de compradores, meses activos y cobertura. Contrastar compradores seleccionados con sus fichas públicas. | El proveedor puede explicar y reproducir al menos un conteo y usarlo para tomar una decisión de prospección. Incorporar montos tras validar moneda, impuestos, exclusiones y granularidad. |
| 5. Extensiones evaluadas por separado | Considerar concentración, crecimiento interanual, cotizaciones, planes de compra y consultas en vivo. Estudiar aparte precios, pronósticos y adjudicación. | Cada extensión tiene una decisión concreta, fuente accesible, población definida y método verificable. |

## Factibilidad y decisiones metodológicas

- **Costo y espacio.** El inventario local ocupa aproximadamente 2,19 GB. La fase de conteos puede trabajar por mes, leyendo solo las columnas relevantes de los Parquet con el entorno existente. No necesita nuevos datos masivos ni credenciales.
- **Granularidad.** Las cabeceras son la unidad para conteos y montos de orden. Las líneas sirven para categorías y las ofertas para participación. Antes de cualquier unión hay que medir claves repetidas y no coincidentes en ambos lados para prevenir multiplicaciones de filas.
- **Reproducibilidad.** Registrar archivo, mes, fecha de corte, URL, ETag y hash del ZIP. Conservar las fuentes en su ubicación local y versionar documentación y definiciones. Las fichas y reportes que cubren operaciones ya observadas sirven para contrastar, no para sumar observaciones.
- **Sesgos y cambios.** Informar filas con errores, categorías desconocidas y cobertura por mecanismo. Separar la ubicación administrativa del destino de entrega. Los cambios de reglas o de cobertura pueden producir saltos sin un cambio equivalente en la demanda.
- **Alcance de esta fase.** Se entrega documentación y evidencia diagnóstica. El flujo de ingesta existente sigue siendo el punto de partida para fases posteriores.

## Decisiones para trabajar juntos

1. Elegir el primer producto o servicio y el nivel de categoría que refleja cómo compite. Un código estrecho mejora la comparabilidad y puede dejar fuera sustitutos o artículos mal clasificados.
2. Comparar una vista de órdenes enviadas con otra que exija un estado más avanzado y acordar cuál refleja mejor la decisión comercial.
3. Comparar conteo de órdenes y meses activos para los candidatos. Definir un mínimo de actividad con los datos observados y la capacidad comercial del proveedor.
4. Decidir si el primer informe requiere conciliar los montos con las cifras oficiales o si el conteo basta para priorizar compradores.
