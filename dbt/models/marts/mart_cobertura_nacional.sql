-- Grano: canal. Controles nacionales de la población de actividad, comparables con el piloto.
-- neto_sin_clase es el neto monetario de líneas sin clase (Convenio Marco sin clasificar).
with sin_clase as (
    select canal, sum(neto_monetario) as neto_sin_clase
    from {{ ref('fct_oc_clase') }}
    where en_actividad and clase = 'SIN_CLASIFICAR'
    group by canal
)
select
    o.canal,
    count(*)                                      as ordenes,
    count(*) filter (where o.es_monetaria)        as monetarias,
    sum(o.lineas)                                 as lineas,
    sum(o.lineas_sin_clase)                       as sin_clase,
    sum(o.neto_monetario)                         as neto,
    coalesce(any_value(s.neto_sin_clase), 0)      as neto_sin_clase
from {{ ref('fct_oc') }} as o
left join sin_clase as s using (canal)
where o.en_actividad
group by o.canal
