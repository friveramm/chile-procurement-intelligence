{#
  Funciones de tabla de DuckDB para recalcular métricas con filtros combinados desde DBeaver.
  Se crean en el post-hook de registro_funciones, después de los hechos, porque DuckDB valida las
  tablas al crear una macro. Usan exactamente las mismas macros de métricas que los marts.
  Los nombres no llevan el catálogo de la base, para seguir siendo válidos al publicar el archivo.
#}
{% macro crear_funciones_tabla() %}
{% set base_mercado %}
    select
        'filtro' as filtro,
        orden,
        sum(neto_monetario)                                                  as valor,
        case when count(neto_lineas) = count(*) then sum(neto_lineas) end    as neto_lineas,
        any_value(moneda_oc)                                                 as moneda_oc,
        any_value(proveedor_key)                                             as proveedor_key,
        any_value(organismo)                                                 as organismo,
        bool_or(orden_con_negativas)                                         as orden_con_negativas,
        sum(discrepancias_qp)                                                as discrepancias_qp
    from (
        select orden, neto_monetario, neto_lineas, moneda_oc, proveedor_key, organismo, orden_con_negativas,
               discrepancias_qp, mes, region_codigo, unidad, canal
        from core.fct_oc_producto
        where en_actividad and producto_sel is not null and producto = producto_sel
          and (clase_sel is null or clase = clase_sel)
        union all
        select orden, neto_monetario, neto_lineas, moneda_oc, proveedor_key, organismo, orden_con_negativas,
               discrepancias_qp, mes, region_codigo, unidad, canal
        from core.fct_oc_clase
        where en_actividad and producto_sel is null and (clase_sel is null or clase = clase_sel)
    ) as x
    where (mes_desde is null or mes >= mes_desde)
      and (mes_hasta is null or mes <= mes_hasta)
      and (region_sel is null or region_codigo = region_sel)
      and (organismo_sel is null or organismo = organismo_sel)
      and (unidad_sel is null or unidad = unidad_sel)
      and (canal_sel is null or canal = canal_sel)
    group by orden
{% endset %}
{% set base_accesibilidad %}
    select producto, solicitud, completa, participantes, seleccion, confirmada, activa, neto_vinculado
    from core.fct_cot_solicitud_producto
    where (producto_sel is null or producto = producto_sel)
      and (poblacion_sel = 'total' or poblacion = poblacion_sel)
      and (mes_desde is null or mes >= mes_desde)
      and (mes_hasta is null or mes <= mes_hasta)
      and (region_sel is null or region_codigo = region_sel)
      and (organismo_sel is null or organismo = organismo_sel)
      and (unidad_sel is null or unidad = unidad_sel)
{% endset %}
CREATE OR REPLACE MACRO metricas_mercado(
    clase_sel := NULL, producto_sel := NULL, mes_desde := NULL, mes_hasta := NULL,
    region_sel := NULL, organismo_sel := NULL, unidad_sel := NULL, canal_sel := NULL
) AS TABLE
{{ metricas_mercado_sql(base_mercado, ['filtro']) }};

CREATE OR REPLACE MACRO metricas_accesibilidad(
    producto_sel := NULL, poblacion_sel := 'unico', mes_desde := NULL, mes_hasta := NULL,
    region_sel := NULL, organismo_sel := NULL, unidad_sel := NULL
) AS TABLE
{{ metricas_accesibilidad_sql(base_accesibilidad, ['producto'], 'core.fct_cot_participacion') }};
{% endmacro %}
