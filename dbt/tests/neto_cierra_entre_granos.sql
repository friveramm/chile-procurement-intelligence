-- El neto monetario es idéntico (DECIMAL exacto) al agregarlo desde líneas, OC, OC × clase y OC × producto.
with netos as (
    select 'lineas' as nivel, sum(l.neto_linea) as neto
    from {{ ref('int_oc__lineas') }} as l
    join {{ ref('fct_oc') }} as o using (orden)
    where o.es_monetaria
    union all select 'fct_oc', sum(neto_monetario) from {{ ref('fct_oc') }}
    union all select 'fct_oc_clase', sum(neto_monetario) from {{ ref('fct_oc_clase') }}
    union all select 'fct_oc_producto', sum(neto_monetario) from {{ ref('fct_oc_producto') }}
    union all select 'mart_cobertura_nacional', sum(neto) from {{ ref('mart_cobertura_nacional') }}
)
select * from netos where neto is distinct from (select neto from netos where nivel = 'lineas')
