-- Grano: unidad de compra. En las OC de 2025 cada unidad pertenece a un solo organismo (prueba unidad_un_organismo).
-- La región no es un atributo de la unidad: varía entre OC de una misma unidad y por eso vive en los hechos.
with oc as (
    select
        codigo(unidad_txt)              as unidad,
        min(codigo(organismo_txt))      as organismo,
        mode(unidad_nombre)             as nombre
    from {{ ref('int_oc__lineas') }}
    where codigo(unidad_txt) is not null
    group by 1
),
directorio as (
    select
        unidad,
        min(organismo)                  as organismo,
        mode(unidad_nombre)             as nombre,
        min(r.region_codigo)            as region_directorio_codigo
    from {{ ref('stg_accesibilidad__solicitudes') }} as s
    left join {{ ref('region_etiquetas') }} as r on r.etiqueta = s.region_directorio_txt
    where unidad is not null
    group by 1
)
select
    coalesce(oc.unidad, d.unidad)        as unidad,
    coalesce(oc.organismo, d.organismo)  as organismo,
    coalesce(oc.nombre, d.nombre)        as nombre,
    d.organismo                          as organismo_directorio,
    d.region_directorio_codigo,
    oc.unidad is not null                as en_oc,
    d.unidad is not null                 as en_cotizaciones,
    oc.organismo is not distinct from d.organismo or oc.unidad is null or d.organismo is null as organismo_coincide
from oc
full outer join directorio as d using (unidad)
