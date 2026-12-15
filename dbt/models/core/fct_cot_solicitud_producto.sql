-- Grano: solicitud de Compra Ágil × producto de interés (tóner 44103103 o catering 90101603).
-- Integra los resultados del piloto anual con las claves conformadas del modelo.
-- Población de participación: `completa` (identificación completa y al menos un participante).
select
    c.solicitud,
    c.producto,
    c.poblacion,                                       -- unico: un solo código solicitado; multiple: varios
    s.periodo,
    cast(right(s.periodo, 2) as integer)               as mes,
    s.fecha_publicacion,
    s.fecha_cierre,
    s.unidad,
    s.organismo,
    r.region_codigo,
    s.estado,
    s.sin_id,
    s.participantes,
    s.sin_id = 0 and s.participantes > 0               as completa,
    s.codigos,
    s.seleccion,
    s.elegida_rut_alias,
    s.referencias,
    c.resultado,
    c.horizonte,
    c.localizada,
    c.confirmada,
    c.activa,
    c.neto_vinculado,
    c.confirmada_en_2026
from {{ ref('stg_accesibilidad__cohortes') }} as c
join {{ ref('stg_accesibilidad__solicitudes') }} as s using (solicitud)
left join {{ ref('region_etiquetas') }} as r on r.etiqueta = s.region_directorio_txt
