{#
  Métricas de mercado de una entidad (clase o producto) para un tipo de corte.
  Cada tipo de corte se materializa en su propio modelo: así cada consulta procesa ~2,7 millones
  de filas OC × entidad en vez de 11 millones, y cabe en 1 GB de memoria de DuckDB.
#}
{% macro metricas_por_corte(entidad, corte_tipo) %}
{%- set valor_corte = {'anual': "'" ~ var('anio') ~ "'", 'mes': 'f.periodo',
                       'region': 'f.region_codigo', 'canal': 'f.canal'}[corte_tipo] -%}
{% set base %}
    select
        f.{{ entidad }}, '{{ corte_tipo }}' as corte_tipo, {{ valor_corte }} as corte,
        f.orden, f.neto_monetario as valor, f.neto_lineas, f.moneda_oc,
        f.proveedor_key, f.organismo, f.orden_con_negativas, f.discrepancias_qp
    from {{ ref('fct_oc_' ~ entidad) }} as f
    where f.en_actividad
{% endset %}
{{ metricas_mercado_sql(base, [entidad, 'corte_tipo', 'corte']) }}
{% endmacro %}
