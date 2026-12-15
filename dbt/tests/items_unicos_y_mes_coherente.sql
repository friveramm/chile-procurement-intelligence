-- Cada OC tiene ítems únicos y su fecha de envío pertenece al mes del archivo.
select orden, items_distintos, lineas, fecha_envio, periodo_archivo
from {{ ref('int_oc__cabeceras') }}
where items_distintos <> lineas or strftime(fecha_envio, '%Y-%m') <> periodo_archivo
