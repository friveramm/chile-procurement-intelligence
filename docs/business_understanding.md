# Definición del problema de negocio

| Elemento | Definición |
| --- | --- |
| Cliente objetivo | Empresas interesadas en venderle al Estado chileno. |
| Problema | Dificultad para identificar oportunidades comerciales en el mercado público. |
| Objetivo general | Transformar datos de contratación pública en inteligencia comercial. |
| Alcance geográfico | Chile, con la cobertura efectiva de las fuentes seleccionadas. |
| Alcance temporal inicial | Año calendario 2025. Los meses cerrados de 2026 quedan disponibles para comparaciones posteriores. |
| Usuarios finales | Analistas comerciales, equipos de estrategia, gerentes y proveedores. |
| Resultado esperado | Plataforma analítica con indicadores y recomendaciones comerciales sustentadas en evidencia. |
| Decisión priorizada para el MVP | **Elegir categorías y organismos compradores a los que vender.** |

El punto de partida es un producto o servicio que el proveedor puede entregar. El MVP debe ayudarle a localizar su categoría en los datos de compras, comparar su actividad y elaborar una lista corta de organismos que compran en ella de forma recurrente. La lista sirve para investigar compradores. Cada proveedor debe evaluar el ajuste de su oferta, la logística y los requisitos de participación en Mercado Público.

## Preguntas de negocio y viabilidad

**MVP** indica que hay datos candidatos y que el indicador aún requiere las pruebas descritas en la [hoja de ruta](roadmap.md). **Condicional** indica que faltan definiciones o evidencia adicional. **Posterior** indica que la pregunta queda fuera del alcance inicial.

| ID | Pregunta de negocio | Área | Fuente y viabilidad |
| --- | --- | --- | --- |
| BQ01 | ¿Cuánto compra el Estado y cómo evoluciona este mercado? | Tamaño de mercado | **MVP acotado**. Las órdenes masivas permiten contar compras observadas en Mercado Público y describir el perfil mensual de 2025. La valorización requiere validar montos y exclusiones. Para medir evolución interanual hacen falta períodos comparables. |
| BQ02 | ¿Qué categorías presentan mayor demanda? | Demanda | **MVP**. Las líneas de orden permiten contar órdenes distintas por categoría. Los montos por categoría requieren validar la jerarquía, las monedas y el valor de la línea. |
| BQ03 | ¿Qué categorías están creciendo más rápidamente? | Crecimiento | **Condicional**. Comparar órdenes en períodos cerrados equivalentes, con una base mínima y controles por cambios en categorías, cobertura y modalidades. |
| BQ04 | ¿Quiénes son los principales compradores? | Clientes | **MVP**. Usar el código de organismo comprador en órdenes y cruzar su identidad con el directorio o la ficha oficial. Comparar compradores dentro de la categoría seleccionada. |
| BQ05 | ¿Quiénes son los principales proveedores? | Competencia | **Condicional**. Órdenes para identificar ventas observadas, previa validación de la identidad del proveedor. Usar ofertas de licitación por separado para analizar participación. |
| BQ06 | ¿Qué tan concentrado está cada mercado? | Competencia | **Condicional**. Las órdenes permiten estimar concentración de ventas observadas con una definición de categoría, período, valor y proveedor. Validar cobertura y tamaño de los grupos antes de comparar. |
| BQ07 | ¿Qué patrones estacionales existen? | Temporalidad | **Posterior**. Un año permite describir meses. Para hablar de estacionalidad recurrente hacen falta varios ciclos completos comparables. |
| BQ08 | ¿Qué regiones concentran la demanda? | Geografía | **Condicional**. La región de la unidad compradora permite una vista administrativa. El destino de entrega requiere otra variable validada. |
| BQ09 | ¿Qué diferencias de precios existen entre compradores? | Precios | **Posterior**. Órdenes y ofertas tienen precios unitarios candidatos. Comparar especificaciones, unidad, cantidad, moneda e impuestos. Separar precio ofertado y comprado. |
| BQ10 | ¿Qué mercados presentan oportunidades de entrada para nuevos proveedores? | Estrategia | **MVP como filtro inicial**. Usar actividad por categoría y recurrencia de compradores. Licitaciones, cotizaciones y planes de compra podrían añadir contexto. La lista corta no estima probabilidades de entrada. |
| BQ11 | ¿Cuál podría ser la demanda futura? | Pronóstico | **Posterior**. El historial debe abarcar varios períodos comparables. Los planes de compra son señales de intención y pueden cambiar. |
| BQ12 | ¿Qué factores se relacionan con la adjudicación de una licitación? | Analítica avanzada | **Posterior**. Usar ofertas por línea y resultados después de verificar cobertura, identificación de ganadores múltiples y variables disponibles antes de adjudicar. Las asociaciones serían observacionales. |

## Definiciones candidatas de los indicadores

| Señal | Unidad y definición propuesta | Implicación |
| --- | --- | --- |
| Órdenes observadas | Contar códigos de orden distintos tras aplicar los filtros acordados de estado y fecha. Probar `FechaEnvio` como fecha de referencia y contrastarla con el mes del archivo. | Una orden con varias líneas cuenta una vez. |
| Actividad por categoría | Contar órdenes distintas con alguna línea elegible de la categoría validada. | Una orden puede aparecer en varias categorías. Sus conteos no se suman para calcular el total de órdenes. |
| Actividad por comprador y categoría | Contar órdenes distintas y meses con al menos una orden por organismo y categoría. | La recurrencia distingue una relación de compra sostenida de un pedido puntual. |
| Valor de órdenes observadas | Sumar un monto de cabecera en CLP validado por orden elegible. Documentar los impuestos, la moneda y las exclusiones. | Describe órdenes publicadas según la definición del proyecto. Los pagos y el gasto fiscal total quedan fuera de esa medida. |
| Valor por categoría | Sumar valores de línea comparables con la política aprobada de moneda e impuestos. Mostrar el valor faltante o no convertible por separado. | Sumar montos de cabecera por categoría duplicaría parte de la demanda. |

Cada indicador debe mostrar período, filtros, cobertura y denominador. ChileCompra incluye estados diferentes y publica referencias de órdenes excluidas de sus cifras. Antes de comparar montos con las cifras oficiales, hay que conciliar la metodología y registrar las diferencias. Véase el [inventario y la verificación de fuentes](data_sources.md).

**Criterio de éxito.** Un proveedor puede comparar categorías, identificar organismos con compras recurrentes en una categoría relevante y explicar por qué eligió investigar a cada comprador. La primera versión se apoya en conteos y meses activos. Los montos quedan sujetos a validación.
