-- Grano: producto × población × corte (anual, mes de publicación o región del directorio).
-- Población principal: `unico` (solicitudes de un solo código). `total` une `unico` y `multiple`:
-- no se deben sumar las tres poblaciones.
{% set base %}
    select
        f.producto, p.poblacion, c.corte_tipo, c.corte,
        f.solicitud, f.completa, f.participantes, f.seleccion, f.confirmada, f.activa, f.neto_vinculado
    from {{ ref('fct_cot_solicitud_producto') }} as f,
        lateral (values (f.poblacion), ('total')) as p(poblacion),
        lateral (values ('anual', '{{ var("anio") }}'), ('mes', f.periodo), ('region', f.region_codigo)) as c(corte_tipo, corte)
{% endset %}
{{ metricas_accesibilidad_sql(base, ['producto', 'poblacion', 'corte_tipo', 'corte'], ref('fct_cot_participacion')) }}
