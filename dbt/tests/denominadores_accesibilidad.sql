-- Cadena de poblaciones: valorizadas ≤ activas ≤ confirmadas ≤ coherentes ≤ solicitudes, y n + incompletas = solicitudes.
select * from {{ ref('mart_accesibilidad_producto') }}
where not (valorizadas <= activas and activas <= confirmadas and confirmadas <= seleccion_coherente
           and seleccion_coherente <= solicitudes and n + incompletas = solicitudes)
