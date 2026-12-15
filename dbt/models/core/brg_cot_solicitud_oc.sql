-- Puente entre solicitudes y las OC que referencian. Una solicitud puede citar varias OC.
-- `oc_en_modelo` indica si la OC está en fct_oc (enviadas en el año analizado).
select
    e.*,
    o.orden is not null as oc_en_modelo
from {{ ref('stg_accesibilidad__enlaces') }} as e
left join {{ ref('fct_oc') }} as o using (orden)
