{{ config(post_hook=["{{ crear_funciones_tabla() }}"]) }}
-- Catálogo de las funciones de tabla creadas para consultar combinaciones de filtros.
-- Las dependencias declaradas garantizan que se creen después de los hechos.
-- depends_on: {{ ref('fct_oc_clase') }}, {{ ref('fct_oc_producto') }}, {{ ref('fct_cot_solicitud_producto') }}, {{ ref('fct_cot_participacion') }}
select * from (values
    ('metricas_mercado',
     'clase_sel, producto_sel, mes_desde, mes_hasta, region_sel, organismo_sel, unidad_sel, canal_sel',
     'Métricas de mercado de las OC de actividad que cumplen todos los filtros indicados. Sin clase ni producto, cada OC aporta su total.'),
    ('metricas_accesibilidad',
     'producto_sel, poblacion_sel (unico por defecto, multiple o total), mes_desde, mes_hasta, region_sel, organismo_sel, unidad_sel',
     'Intensidad competitiva, selección y vinculación de Compra Ágil para tóner y catering. Una fila por producto.')
) as t(funcion, parametros, descripcion)
