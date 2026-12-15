-- Grano: solicitud de Compra Ágil con respuesta (tóner o catering). Organismo y región provienen del directorio oficial.
select
    solicitud,
    mes                                         as periodo,
    cast(publicada as date)                     as fecha_publicacion,
    cast(cierre as date)                        as fecha_cierre,
    unidad,
    organismo,
    institucion                                 as organismo_nombre,
    nombre_unidad                               as unidad_nombre,
    region                                      as region_directorio_txt,
    estado,
    sin_id,
    participantes,
    codigos,
    seleccion,
    elegida                                     as elegida_rut_alias,
    referencias
from {{ source('accesibilidad', 'solicitudes') }}
