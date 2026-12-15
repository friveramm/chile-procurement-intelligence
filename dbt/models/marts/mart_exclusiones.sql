-- Grano: canal × moneda × primer motivo de exclusión, población de actividad.
-- Explica qué parte de la actividad no entra al neto y por qué.
select
    canal,
    moneda_oc                                     as moneda,
    motivo,
    count(*)                                      as ordenes,
    sum(lineas)                                   as lineas,
    sum(lineas_sin_clase)                         as lineas_sin_clase,
    sum(neto_lineas_total) filter (where moneda_oc = 'CLP') as neto_lineas_clp_publicado
from {{ ref('fct_oc') }}
where en_actividad
group by all
