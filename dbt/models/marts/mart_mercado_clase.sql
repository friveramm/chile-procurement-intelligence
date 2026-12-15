{{ config(materialized='view') }}
-- Grano: clase × corte (anual, mes, región o canal). Población de actividad de las OC.
-- Une los cuatro modelos int_metricas__clase_*: cada corte se recalcula desde las OC, nunca se suman cortes.
-- No se deben sumar filas entre cortes ni entre clases: una OC puede tener varias clases.
select m.*, d.nivel3 as clase_nombre, d.en_catalogo
from (
    {%- for c in ['anual', 'mes', 'region', 'canal'] %}
    select * from {{ ref('int_metricas__clase_' ~ c) }}{{ ' union all' if not loop.last }}
    {%- endfor %}
) as m
left join {{ ref('dim_clase') }} as d using (clase)
