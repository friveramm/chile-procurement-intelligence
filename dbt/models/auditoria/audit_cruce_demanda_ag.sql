-- Cruce entre implementaciones: demanda AG anual por producto y organismo calculada en SQL desde
-- fct_oc_producto frente a la calculada en Python por el piloto de accesibilidad.
select
    p.producto,
    p.organismo,
    p.oc_ag_2025                    as oc_piloto,
    m.oc_ag_anual                   as oc_modelo,
    p.demanda_ag_2025               as demanda_piloto,
    m.demanda_ag_anual              as demanda_modelo,
    case when coalesce(p.oc_ag_2025, 0) = coalesce(m.oc_ag_anual, 0)
          and p.demanda_ag_2025 is not distinct from m.demanda_ag_anual then 'coincide' else 'DIFERENTE' end as resultado
from {{ ref('stg_accesibilidad__organismo') }} as p
left join {{ ref('mart_accesibilidad_organismo') }} as m using (producto, organismo)
where p.organismo is not null
