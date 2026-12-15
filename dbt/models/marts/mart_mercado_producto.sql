{{ config(materialized='view') }}
-- Grano: producto × corte (anual, mes, región o canal). Misma metodología que mart_mercado_clase.
-- Una OC con varios productos aparece en cada uno: las órdenes por producto no suman las de la clase.
select m.*, d.clase, d.nombre as producto_nombre, d.en_catalogo
from (
    {%- for c in ['anual', 'mes', 'region', 'canal'] %}
    select * from {{ ref('int_metricas__producto_' ~ c) }}{{ ' union all' if not loop.last }}
    {%- endfor %}
) as m
left join {{ ref('dim_producto') }} as d using (producto)
