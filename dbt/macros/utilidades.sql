{# Condición de unión que trata NULL como valor igual, para grupos con claves nulas. #}
{% macro unir_por(izq, der, columnas) -%}
    {%- for c in columnas %}{{ ' and ' if not loop.first }}{{ izq }}.{{ c }} is not distinct from {{ der }}.{{ c }}{% endfor -%}
{%- endmacro %}

{% macro lista_estados_actividad() -%}
    ({%- for e in var('estados_actividad') %}'{{ e }}'{{ ', ' if not loop.last }}{% endfor -%})
{%- endmacro %}

{# Convierte una lista de columnas a DOUBLE conservando sus nombres (para UNPIVOT). #}
{% macro columnas_double(columnas) -%}
    {%- for c in columnas %}{{ c }}::double as {{ c }}{{ ', ' if not loop.last }}{% endfor -%}
{%- endmacro %}
