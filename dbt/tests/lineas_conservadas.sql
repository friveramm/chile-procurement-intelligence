-- Las uniones no multiplican ni pierden líneas: el mismo total en la fuente y en cada grano.
with conteos as (
    select 'fuente' as nivel, count(*) as lineas from {{ source('chilecompra', 'ordenes_de_compra') }}
    union all select 'staging', count(*) from {{ ref('stg_chilecompra__oc_lineas') }}
    union all select 'int_oc__lineas', count(*) from {{ ref('int_oc__lineas') }}
    union all select 'fct_oc', sum(lineas) from {{ ref('fct_oc') }}
    union all select 'fct_oc_clase', sum(lineas) from {{ ref('fct_oc_clase') }}
    union all select 'fct_oc_producto', sum(lineas) from {{ ref('fct_oc_producto') }}
)
select * from conteos where lineas <> (select lineas from conteos where nivel = 'fuente')
