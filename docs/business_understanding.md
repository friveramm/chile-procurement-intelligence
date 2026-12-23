# Definición del problema de negocio

| Elemento | Definición |
| --- | --- |
| Cliente objetivo | Proveedores de software, servicios TI, hardware y redes interesados en venderle al Estado chileno. |
| Problema | Dificultad para identificar oportunidades comerciales en el mercado público. |
| Objetivo general | Transformar datos de contratación pública en inteligencia comercial. |
| Alcance geográfico | Chile, con la cobertura efectiva de las fuentes seleccionadas. |
| Alcance temporal inicial | Año calendario 2025. Los meses cerrados de 2026 quedan disponibles para comparaciones posteriores. |
| Usuarios finales | Analistas comerciales, equipos de estrategia, gerentes y proveedores. |
| Resultado esperado | Plataforma analítica con indicadores y recomendaciones comerciales sustentadas en evidencia. |
| Decisión priorizada para el MVP | **Entender cómo se distribuye la demanda TI entre tipos de entidades públicas, productos, meses y territorios.** |

El punto de partida puede ser un producto, un tipo de institución o un territorio. El MVP permite comparar, por ejemplo, qué software compraron universidades y municipalidades en 2025, qué monto registraron y cómo se distribuyeron sus órdenes por mes y región. El organismo y la unidad compradora aportan las claves para clasificar las compras y respaldar los indicadores.

La [especificación del estudio de demanda TI](especificacion_demanda_ti_2025.md) define las salidas que deben cruzar tipo de institución con producto, frecuencia, monto, mes y territorio.

## Alcance del estudio TI

El estudio de TI institucional usa las órdenes de compra de 2025. Parte de las clases de `core.dim_clase` presentes en el catálogo de ChileCompra que cumplen la siguiente regla. Los prefijos se aplican al código de clase.

| Rubro | Criterio de inclusión | Clases en el catálogo local |
| --- | --- | ---: |
| Software | Prefijo `4323` | 16 |
| Servicios TI | Prefijo `8111` | 8 |
| Hardware | Prefijos `4320` y `4321` | 15 |
| Redes | Clases `43221700`, `43221800`, `43222500` y `43222600` | 4 |

El rubro Redes también incluye el producto **Cable de redes** (`26121609`), de la clase `26121600`, por su uso en infraestructura de red. La excepción se aplica al código de producto en `core.dim_producto`. La inclusión de otros cables o conectores de fibra óptica requiere evidencia de su uso en redes de datos.

Una orden aceptada o con recepción conforme entra al estudio si tiene al menos una línea de una clase incluida o del producto incorporado por excepción. El total cuenta cada orden una sola vez. Al desglosar por rubro, clase o producto, una orden puede aparecer en varios grupos. Si se mide el monto TI, corresponde sumar el neto de las líneas incluidas bajo los criterios monetarios de la [capa analítica](capa_analitica.md).

En la base local, las 43 clases reúnen 67.348 órdenes distintas. El cable de redes aparece en 1.331 órdenes, de las cuales 783 se suman al recorte. El total es de **68.131 órdenes distintas**, el **3,71 %** de las 1.834.633 órdenes de la población de actividad. El filtro deja fuera, entre otros, telefonía, telecomunicaciones por fibra óptica de la clase `83112300`, suministros de impresión y líneas sin clase asignada. Los servicios catalogados en la familia `8111`, entre ellos los proveedores de internet (`81112101`), sí entran en el estudio. Las líneas sin clase se concentran en Convenio Marco y limitan la cobertura del estudio. Véase el [diagnóstico del catálogo](segmentacion_de_mercado.md).

Para reproducir el resultado, abre `data/warehouse/chile_procurement.duckdb` en DBeaver en modo de solo lectura y ejecuta [la consulta de alcance TI](../dbt/analyses/dbeaver/09_alcance_ti.sql). La fila `Total TI` muestra las clases incluidas completas, los productos incluidos por excepción y las órdenes únicas. La sección «Capa analítica» de la [guía de reproducción](../README.md) documenta cómo construir la base.

## Preguntas de negocio y viabilidad

**MVP** indica que hay datos candidatos y que el indicador aún requiere las pruebas descritas en la [hoja de ruta](roadmap.md). **Condicional** indica que faltan definiciones o evidencia adicional. **Posterior** indica que la pregunta queda fuera del alcance inicial.

| ID | Pregunta de negocio | Área | Fuente y viabilidad |
| --- | --- | --- | --- |
| BQ01 | ¿Cuánto compra el Estado y cómo evoluciona este mercado? | Tamaño de mercado | **MVP acotado**. Las órdenes masivas permiten contar compras observadas en Mercado Público y describir el perfil mensual de 2025. La valorización requiere validar montos y exclusiones. Para medir evolución interanual hacen falta períodos comparables. |
| BQ02 | ¿Qué categorías presentan mayor demanda? | Demanda | **MVP**. Las líneas de orden permiten contar órdenes distintas por categoría. Los montos por categoría requieren validar la jerarquía, las monedas y el valor de la línea. |
| BQ03 | ¿Qué categorías están creciendo más rápidamente? | Crecimiento | **Condicional**. Comparar órdenes en períodos cerrados equivalentes, con una base mínima y controles por cambios en categorías, cobertura y modalidades. |
| BQ04 | ¿Qué tipos de entidades públicas compran cada producto TI? | Demanda institucional | **MVP**. Usar el código de organismo para vincular cada orden con un tipo institucional respaldado por una referencia aplicable a 2025. Comparar grupos dentro de la categoría seleccionada. |
| BQ05 | ¿Quiénes son los principales proveedores? | Competencia | **Condicional**. Órdenes para identificar ventas observadas, previa validación de la identidad del proveedor. Usar ofertas de licitación por separado para analizar participación. |
| BQ06 | ¿Qué tan concentrado está cada mercado? | Competencia | **Condicional**. Las órdenes permiten estimar concentración de ventas observadas con una definición de categoría, período, valor y proveedor. Validar cobertura y tamaño de los grupos antes de comparar. |
| BQ07 | ¿Qué patrones estacionales existen? | Temporalidad | **Posterior**. Un año permite describir meses. Para hablar de estacionalidad recurrente hacen falta varios ciclos completos comparables. |
| BQ08 | ¿Qué regiones concentran la demanda? | Geografía | **Condicional**. La región de la unidad compradora permite una vista administrativa. El destino de entrega requiere otra variable validada. |
| BQ09 | ¿Qué diferencias de precios existen entre compradores? | Precios | **Posterior**. Órdenes y ofertas tienen precios unitarios candidatos. Comparar especificaciones, unidad, cantidad, moneda e impuestos. Separar precio ofertado y comprado. |
| BQ10 | ¿Qué segmentos institucionales presentan demanda observada para un producto? | Estrategia | **MVP como filtro inicial**. Comparar órdenes, montos y entidades activas por tipo institucional. Licitaciones, cotizaciones y planes de compra podrían añadir contexto. |
| BQ11 | ¿Cuál podría ser la demanda futura? | Pronóstico | **Posterior**. El historial debe abarcar varios períodos comparables. Los planes de compra son señales de intención y pueden cambiar. |
| BQ12 | ¿Qué factores se relacionan con la adjudicación de una licitación? | Analítica avanzada | **Posterior**. Usar ofertas por línea y resultados después de verificar cobertura, identificación de ganadores múltiples y variables disponibles antes de adjudicar. Las asociaciones serían observacionales. |

## Definiciones candidatas de los indicadores

| Señal | Unidad y definición propuesta | Implicación |
| --- | --- | --- |
| Órdenes observadas | Contar códigos de orden distintos tras aplicar los filtros acordados de estado y fecha. Probar `FechaEnvio` como fecha de referencia y contrastarla con el mes del archivo. | Una orden con varias líneas cuenta una vez. |
| Actividad por categoría | Contar órdenes distintas con alguna línea elegible de la categoría validada. | Una orden puede aparecer en varias categorías. Sus conteos no se suman para calcular el total de órdenes. |
| Actividad por tipo institucional y categoría | Contar órdenes distintas y organismos activos por tipo, categoría y mes. | Permite distinguir grupos con demanda repartida entre muchas entidades de grupos con actividad concentrada. |
| Valor de órdenes observadas | Sumar un monto de cabecera en CLP validado por orden elegible. Documentar los impuestos, la moneda y las exclusiones. | Describe órdenes publicadas según la definición del proyecto. Los pagos y el gasto fiscal total quedan fuera de esa medida. |
| Valor por categoría | Sumar valores de línea comparables con la política aprobada de moneda e impuestos. Mostrar el valor faltante o no convertible por separado. | Sumar montos de cabecera por categoría duplicaría parte de la demanda. |

Cada indicador debe mostrar período, filtros, cobertura y denominador. ChileCompra incluye estados diferentes y publica referencias de órdenes excluidas de sus cifras. Antes de comparar montos con las cifras oficiales, hay que conciliar la metodología y registrar las diferencias. Véase el [inventario y la verificación de fuentes](data_sources.md).

**Criterio de éxito.** Un usuario puede seleccionar un producto, comparar órdenes, entidades activas y montos entre tipos institucionales, y explicar cómo se distribuyen esos resultados durante 2025 por región y comuna. Las cifras incluyen su definición, cobertura y un detalle de respaldo que permite reproducirlas.
