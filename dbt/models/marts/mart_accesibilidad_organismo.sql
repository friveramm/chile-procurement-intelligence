-- Grano: producto × organismo, población principal (`unico`). Une la intensidad competitiva de
-- las cotizaciones con la demanda AG anual observada en las OC del mismo producto y organismo.
-- El neto vinculado y la demanda AG anual miden cosas distintas y no se suman.
{% set base %}
    select f.producto, f.organismo, f.solicitud, f.completa, f.participantes, f.seleccion,
           f.confirmada, f.activa, f.neto_vinculado
    from {{ ref('fct_cot_solicitud_producto') }} as f
    where f.poblacion = 'unico'
{% endset %}
with acc as (
    {{ metricas_accesibilidad_sql(base, ['producto', 'organismo'], ref('fct_cot_participacion')) }}
),
demanda as (
    select producto, organismo, count(*) as oc_ag, sum(neto_monetario) as demanda_ag
    from {{ ref('fct_oc_producto') }}
    where canal = 'AG' and es_monetaria
      and producto in (select distinct producto from {{ ref('fct_cot_solicitud_producto') }})
    group by all
)
select a.*, o.nombre as organismo_nombre, d.oc_ag as oc_ag_anual, d.demanda_ag as demanda_ag_anual
from acc as a
left join demanda as d using (producto, organismo)
left join {{ ref('dim_organismo') }} as o using (organismo)
