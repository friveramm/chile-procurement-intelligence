{#
  Única implementación SQL de las métricas de accesibilidad (summary() del piloto de Compra Ágil).

  base_sql: una fila por solicitud × producto con grupos..., solicitud, completa, participantes,
    seleccion, confirmada, activa, neto_vinculado.
  La participación se cuenta una vez por proveedor y solicitud. Las solicitudes con identificación
  incompleta cuentan en `solicitudes` pero no en n ni en las participaciones.
#}
{% macro metricas_accesibilidad_sql(base_sql, grupos, participaciones) %}
{%- set g = grupos | join(', ') -%}
with base as (
    {{ base_sql }}
),
resumen as (
    select
        {{ g }},
        count(*)                                                        as solicitudes,
        count(*) filter (where not completa)                            as incompletas,
        count(*) filter (where completa)                                as n,
        avg(participantes) filter (where completa)                      as media,
        stddev_pop(participantes::double) filter (where completa)       as desv_pob,
        quantile_cont(participantes, [0, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99, 1])
            filter (where completa)                                     as q,
        sum(participantes) filter (where completa)                      as participaciones,
        count(*) filter (where completa and participantes = 1)          as uno,
        count(*) filter (where seleccion = 'coherente')                 as seleccion_coherente,
        count(*) filter (where confirmada)                              as confirmadas,
        count(*) filter (where activa)                                  as activas,
        count(neto_vinculado)                                           as valorizadas,
        sum(neto_vinculado)                                             as neto_vinculado
    from base
    group by {{ g }}
),
pesos as (
    -- Participaciones por proveedor dentro del grupo. La unión es 1:N y cada par es único.
    select {{ columnas('b', grupos) }}, p.proveedor_rut_alias as actor, count(*) as w
    from base as b
    join {{ participaciones }} as p using (solicitud)
    where b.completa
    group by {{ columnas('b', grupos) }}, p.proveedor_rut_alias
),
concentracion as (
    select
        {{ g }},
        count(*)                                                  as proveedores,
        10000.0 * sum(w * w)::double / (sum(w)::double * sum(w)::double) as hhi_participacion
    from pesos
    group by {{ g }}
)
select
    {{ columnas('r', grupos) }},
    r.solicitudes, r.incompletas, r.n, r.media, r.desv_pob,
    r.q[1]::double as p0, r.q[2]::double as p10, r.q[3]::double as p25, r.q[4]::double as p50,
    r.q[5]::double as p75, r.q[6]::double as p90, r.q[7]::double as p95, r.q[8]::double as p99,
    r.q[9]::double as p100, (r.q[5] - r.q[3])::double as ric,
    coalesce(c.proveedores, 0)                 as proveedores,
    coalesce(r.participaciones, 0)             as participaciones,
    r.uno,
    r.uno / nullif(r.n, 0)                     as fraccion_uno,
    c.hhi_participacion,
    r.seleccion_coherente,
    r.confirmadas,
    r.confirmadas / nullif(r.seleccion_coherente, 0) as confirmacion_sobre_coherentes,
    r.activas,
    r.activas / nullif(r.confirmadas, 0)       as actividad_sobre_confirmadas,
    r.valorizadas,
    r.neto_vinculado,
    r.n >= {{ var('umbral_mediana_n') }}       as mediana_publicable
from resumen as r
left join concentracion as c on {{ unir_por('r', 'c', grupos) }}
{% endmacro %}
