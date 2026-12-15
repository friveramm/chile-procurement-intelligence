-- Grano: organismo comprador (CodigoOrganismoPublico). Une los organismos de las OC y los del directorio de cotizaciones.
with oc as (
    select codigo(organismo_txt) as organismo, mode(organismo_nombre) as nombre
    from {{ ref('int_oc__lineas') }}
    where codigo(organismo_txt) is not null
    group by 1
),
cot as (
    select organismo, mode(organismo_nombre) as nombre
    from {{ ref('stg_accesibilidad__solicitudes') }}
    where organismo is not null
    group by 1
)
select
    coalesce(oc.organismo, cot.organismo)  as organismo,
    coalesce(oc.nombre, cot.nombre)        as nombre,
    oc.organismo is not null               as en_oc,
    cot.organismo is not null              as en_cotizaciones
from oc
full outer join cot using (organismo)
