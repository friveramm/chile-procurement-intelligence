{#
  Única implementación de las métricas de mercado (metodología del piloto de segmentación).

  base_sql: consulta con una fila por OC dentro de cada grupo y estas columnas:
    grupos..., orden, valor (neto monetario o NULL), neto_lineas, moneda_oc, proveedor_key,
    organismo, orden_con_negativas, discrepancias_qp
  grupos: columnas que definen cada corte. Todo se recalcula dentro del grupo desde el grano OC,
    por eso ninguna métrica no aditiva se suma entre cortes.

  La usan los marts precalculados y la función metricas_mercado() que filtra combinaciones.
#}
{% macro columnas(alias, grupos) -%}
    {%- for c in grupos %}{{ alias }}.{{ c }}{{ ', ' if not loop.last }}{% endfor -%}
{%- endmacro %}

{% macro metricas_mercado_sql(base_sql, grupos) %}
{%- set g = grupos | join(', ') -%}
{%- set lados = [('prov', 'proveedor_key'), ('comp', 'organismo')] -%}
{%- set tolerancia = var('tolerancia_sensibilidad_hhi') -%}
with base as (
    {{ base_sql }}
),
resumen as (
    select
        {{ g }},
        count(*)                                     as ordenes,
        count(valor)                                 as monetarias,
        sum(valor)                                   as neto,
        count(distinct organismo)                    as compradores_activos,
        count(distinct proveedor_key)                as proveedores_activos,
        count(*) filter (where moneda_oc = 'CLP' and neto_lineas is not null)         as clp_observables,
        sum(neto_lineas) filter (where moneda_oc = 'CLP' and neto_lineas is not null) as clp_observado,
        min(neto_lineas) filter (where moneda_oc = 'CLP' and neto_lineas is not null) as minimo_observable,
        count(*) filter (where orden_con_negativas)  as oc_con_negativas,
        sum(discrepancias_qp)                        as discrepancias_qp,
        avg(valor)::double                           as media,
        -- Interpolación lineal en (n − 1)p, como distribution() del piloto.
        quantile_cont(valor, [0, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99, 1]) as q
    from base
    group by {{ g }}
),
dispersion as (
    -- Desviación estándar poblacional en dos pasadas: primero la media, luego las desviaciones al cuadrado.
    -- Sumar términos positivos evita la cancelación de stddev_pop en paralelo con medias grandes.
    select {{ columnas('b', grupos) }}, sqrt(avg(power(b.valor::double - r.media, 2))) as desv_pob
    from base as b
    join resumen as r on {{ unir_por('b', 'r', grupos) }}
    where b.valor is not null
    group by {{ columnas('b', grupos) }}
),
{%- for lado, col in lados %}
-- Peso de cada actor del lado {{ lado }}: por frecuencia (oc) y por neto (clp).
pesos_{{ lado }} as (
    select
        {{ g }}, {{ col }} as actor, count(*)::decimal(38, 13) as peso_oc, sum(valor) as peso_clp,
        -- Neto en cienmilésimas de peso como entero exacto, para la influencia sin coma flotante.
        sum((valor * 100000)::decimal(38, 0)::hugeint) as peso_entero
    from base
    group by {{ g }}, {{ col }}
),
{%- for b in ['oc', 'clp'] %}
tot_{{ lado }}_{{ b }} as (
    select
        {{ g }},
        sum(peso)                                              as total,
        coalesce(sum(peso) filter (where actor is null), 0)    as sin_id,
        count(*) filter (where actor is not null)              as activos,
        count(*) filter (where actor is not null and peso > 0) as activos_positivos,
        sum(entero)                                            as total_entero,
        sum(entero * entero)                                   as suma_cuadrados_entera
    from (
        select {{ g }}, actor, peso_{{ b }} as peso, peso_entero as entero
        from pesos_{{ lado }}
        {%- if b == 'clp' %} where peso_clp is not null{% endif %}
    )
    group by {{ g }}
),
idx_{{ lado }}_{{ b }} as (
    -- Cuotas solo con peso positivo y sin peso sin identificar. CRk exige al menos k actores.
    select
        {{ g }},
        10000 * sum(s * s)                                                  as hhi,
        sum(s) filter (where rango <= 1)                                    as cr1,
        case when count(*) >= 5  then sum(s) filter (where rango <= 5)  end as cr5,
        case when count(*) >= 10 then sum(s) filter (where rango <= 10) end as cr10
    from (
        select
            {{ columnas('p', grupos) }},
            p.peso_{{ b }}::double / t.total::double as s,
            row_number() over (partition by {{ columnas('p', grupos) }} order by p.peso_{{ b }} desc) as rango
        from pesos_{{ lado }} as p
        join tot_{{ lado }}_{{ b }} as t on {{ unir_por('p', 't', grupos) }}
        where p.actor is not null and p.peso_{{ b }} is not null and t.total > 0 and t.sin_id = 0
    )
    group by {{ g }}
),
{%- endfor %}
-- Rango de influencia del HHI monetario al retirar cada OC por turno:
-- 10.000 × (S − 2ax + x²) / (T − x)², con S = Σ a², a = total del actor de la OC y x = su neto.
-- Numerador y denominador se calculan con enteros HUGEINT exactos (netos en cienmilésimas de peso):
-- la resta no pierde cifras y el resultado no depende del orden de las sumas en paralelo.
-- Cota: T ≤ 1,5 × 10¹⁸ unidades en el mercado completo, por lo que 2T² < 1,7 × 10³⁸ (máximo de HUGEINT).
infl_{{ lado }} as (
    select
        {{ columnas('b', grupos) }},
        bool_or(b.valor = t.total) as retira_todo,
        min(10000 * (t.suma_cuadrados_entera - 2 * a.peso_entero * x.entero + x.entero * x.entero)::double
            / ((t.total_entero - x.entero) * (t.total_entero - x.entero))::double) as minimo,
        max(10000 * (t.suma_cuadrados_entera - 2 * a.peso_entero * x.entero + x.entero * x.entero)::double
            / ((t.total_entero - x.entero) * (t.total_entero - x.entero))::double) as maximo
    from base as b
    cross join lateral (select (b.valor * 100000)::decimal(38, 0)::hugeint as entero) as x
    join pesos_{{ lado }} as a on {{ unir_por('a', 'b', grupos) }} and a.actor is not distinct from b.{{ col }}
    join tot_{{ lado }}_clp as t on {{ unir_por('t', 'b', grupos) }}
    where b.valor is not null
    group by {{ columnas('b', grupos) }}
),
{%- endfor %}
final as (
    select
        {{ columnas('r', grupos) }},
        r.ordenes,
        r.monetarias,
        r.neto,                                   -- NULL sin OC monetarias: dato ausente, no cero
        r.monetarias / r.ordenes                  as cobertura_oc,
        r.compradores_activos,
        r.proveedores_activos,
        r.clp_observables,
        r.clp_observado,
        case when r.minimo_observable < 0 or coalesce(r.clp_observado, 0) = 0 then null
             else coalesce(r.neto, 0) / r.clp_observado end as cobertura_neto,
        r.oc_con_negativas,
        r.discrepancias_qp,
        r.monetarias                              as n,
        r.media,
        d.desv_pob,
        r.q[1]::double as p0, r.q[2]::double as p10, r.q[3]::double as p25, r.q[4]::double as p50,
        r.q[5]::double as p75, r.q[6]::double as p90, r.q[7]::double as p95, r.q[8]::double as p99,
        r.q[9]::double as p100, (r.q[5] - r.q[3])::double as ric,
        {%- for lado, col in lados %}
        {%- for b in ['oc', 'clp'] %}
        t_{{ lado }}_{{ b }}.activos             as {{ lado }}_{{ b }}_activos,
        t_{{ lado }}_{{ b }}.activos_positivos   as {{ lado }}_{{ b }}_activos_positivos,
        t_{{ lado }}_{{ b }}.sin_id              as {{ lado }}_{{ b }}_sin_id,
        i_{{ lado }}_{{ b }}.hhi                 as {{ lado }}_{{ b }}_hhi,
        i_{{ lado }}_{{ b }}.cr1                 as {{ lado }}_{{ b }}_cr1,
        i_{{ lado }}_{{ b }}.cr5                 as {{ lado }}_{{ b }}_cr5,
        i_{{ lado }}_{{ b }}.cr10                as {{ lado }}_{{ b }}_cr10,
        case
            when t_{{ lado }}_{{ b }}.total is null or t_{{ lado }}_{{ b }}.total <= 0 then 'Sin peso positivo'
            when t_{{ lado }}_{{ b }}.sin_id <> 0 then 'Peso sin identificar'
            when t_{{ lado }}_{{ b }}.activos_positivos = 1 then 'Un solo actor'
            else 'Válido'
        end                                      as {{ lado }}_{{ b }}_estado_hhi,
        {%- endfor %}
        case when f_{{ lado }}.retira_todo or t_{{ lado }}_clp.sin_id <> 0 then null else f_{{ lado }}.minimo end
                                                 as {{ lado }}_min_sin_una,
        case when f_{{ lado }}.retira_todo or t_{{ lado }}_clp.sin_id <> 0 then null else f_{{ lado }}.maximo end
                                                 as {{ lado }}_max_sin_una{{ ',' if not loop.last }}
        {%- endfor %}
    from resumen as r
    left join dispersion as d on {{ unir_por('r', 'd', grupos) }}
    {%- for lado, col in lados %}
    {%- for b in ['oc', 'clp'] %}
    left join tot_{{ lado }}_{{ b }} as t_{{ lado }}_{{ b }} on {{ unir_por('r', 't_' ~ lado ~ '_' ~ b, grupos) }}
    left join idx_{{ lado }}_{{ b }} as i_{{ lado }}_{{ b }} on {{ unir_por('r', 'i_' ~ lado ~ '_' ~ b, grupos) }}
    {%- endfor %}
    left join infl_{{ lado }} as f_{{ lado }} on {{ unir_por('r', 'f_' ~ lado, grupos) }}
    {%- endfor %}
)
select
    *,
    {%- for lado, col in lados %}
    -- Amplitud relativa = (HHI máximo − HHI mínimo al retirar una OC) / HHI original.
    ({{ lado }}_max_sin_una - {{ lado }}_min_sin_una) / {{ lado }}_clp_hhi as {{ lado }}_clp_hhi_amplitud_relativa,
    case
        when {{ lado }}_clp_hhi is null then 'No aplica'
        when {{ lado }}_max_sin_una is null then 'Sensibilidad no evaluable'
        when ({{ lado }}_max_sin_una - {{ lado }}_min_sin_una) / {{ lado }}_clp_hhi <= {{ tolerancia }}
            then 'Baja sensibilidad a la exclusión de una orden'
        else 'Alta sensibilidad a la exclusión de una orden'
    end as {{ lado }}_clp_hhi_sensibilidad,
    {%- endfor %}
    n >= {{ var('umbral_mediana_n') }}                       as mediana_publicable,
    -- Propuesta pendiente: al menos min_obs_cola OC más allá del percentil, n × (1 − p) ≥ mínimo.
    n * 10 >= {{ var('min_obs_cola') }} * 100                as p90_publicable,
    n * 5  >= {{ var('min_obs_cola') }} * 100                as p95_publicable,
    n * 1  >= {{ var('min_obs_cola') }} * 100                as p99_publicable,
    case
        when monetarias = 0 then null
        when cobertura_neto is null then 'Cobertura no evaluable'
        when cobertura_neto < {{ var('umbral_cobertura_advertencia') }} then 'Cobertura baja'
    end                                                      as advertencia_cobertura
from final
{% endmacro %}
