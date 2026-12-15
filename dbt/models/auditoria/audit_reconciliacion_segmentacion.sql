-- Reconciliación con el piloto Python de segmentación (seeds congeladas). Reproduce las 1.594 comparaciones
-- de la prueba de concepto: netos exactos en DECIMAL y métricas en coma flotante con tolerancia relativa 1e-10.
{%- set comunes = ['ordenes', 'monetarias', 'cobertura_oc',
    'prov_oc_activos', 'prov_oc_sin_id', 'prov_oc_hhi', 'prov_oc_cr1', 'prov_oc_cr5', 'prov_oc_cr10',
    'prov_clp_activos', 'prov_clp_sin_id', 'prov_clp_hhi', 'prov_clp_cr1', 'prov_clp_cr5', 'prov_clp_cr10',
    'comp_oc_activos', 'comp_oc_sin_id', 'comp_oc_hhi', 'comp_oc_cr1', 'comp_oc_cr5', 'comp_oc_cr10',
    'comp_clp_activos', 'comp_clp_sin_id', 'comp_clp_hhi', 'comp_clp_cr1', 'comp_clp_cr5', 'comp_clp_cr10',
    'clp_observables', 'cobertura_neto', 'oc_con_negativas',
    'prov_min_sin_una', 'prov_max_sin_una', 'comp_min_sin_una', 'comp_max_sin_una'] -%}
{%- set distribucion = ['n', 'media', 'desv_pob', 'p0', 'p10', 'p25', 'p50', 'p75', 'p90', 'p95', 'p99', 'p100',
    'ric', 'discrepancias_qp'] %}
with piloto as (
    from (select clase, 'anual' as corte_tipo, '{{ var("anio") }}' as corte, {{ columnas_double(comunes + distribucion) }}
          from {{ ref('seg_segmentos') }})
    unpivot include nulls (piloto for metrica in ({{ (comunes + distribucion) | join(', ') }}))
    union all
    from (select clase, 'mes' as corte_tipo, '{{ var("anio") }}-' || lpad(mes::varchar, 2, '0') as corte, {{ columnas_double(comunes) }}
          from {{ ref('seg_mensual') }})
    unpivot include nulls (piloto for metrica in ({{ comunes | join(', ') }}))
    union all
    from (select clase, 'canal' as corte_tipo, canal as corte, {{ columnas_double(comunes) }}
          from {{ ref('seg_mecanismos') }})
    unpivot include nulls (piloto for metrica in ({{ comunes | join(', ') }}))
),
modelo as (
    from (select clase, corte_tipo, corte, {{ columnas_double(comunes + distribucion) }}
          from {{ ref('mart_mercado_clase') }}
          where clase in (select clase from {{ ref('seg_segmentos') }}) and corte_tipo in ('anual', 'mes', 'canal'))
    unpivot include nulls (modelo for metrica in ({{ (comunes + distribucion) | join(', ') }}))
),
flotante as (
    select p.clase, p.corte_tipo, p.corte, p.metrica, p.piloto::varchar as valor_piloto, m.modelo::varchar as valor_modelo,
           abs(p.piloto - m.modelo) / nullif(greatest(abs(p.piloto), abs(m.modelo)), 0) as diferencia_relativa,
           case
               when p.piloto is null and m.modelo is null then 'coincide'
               when p.piloto = m.modelo then 'coincide'
               when abs(p.piloto - m.modelo) <= 1e-10 * greatest(abs(p.piloto), abs(m.modelo)) then 'coincide'
               else 'DIFERENTE'
           end as resultado
    from piloto as p
    left join modelo as m using (clase, corte_tipo, corte, metrica)
),
exacta as (
    -- El piloto guarda 0 cuando la suma es vacía y el modelo guarda NULL: se comparan como 0.
    select p.clase, p.corte_tipo, p.corte, x.metrica, x.piloto::varchar, x.modelo::varchar,
           (abs(x.piloto - x.modelo) / nullif(greatest(abs(x.piloto), abs(x.modelo)), 0))::double,
           case when x.piloto = x.modelo then 'coincide' else 'DIFERENTE' end
    from (
        select clase, 'anual' as corte_tipo, '{{ var("anio") }}' as corte, neto, clp_observado from {{ ref('seg_segmentos') }}
        union all
        select clase, 'mes', '{{ var("anio") }}-' || lpad(mes::varchar, 2, '0'), neto, clp_observado from {{ ref('seg_mensual') }}
        union all
        select clase, 'canal', canal, neto, clp_observado from {{ ref('seg_mecanismos') }}
    ) as p
    left join {{ ref('mart_mercado_clase') }} as m using (clase, corte_tipo, corte),
    lateral (values ('neto', coalesce(p.neto::decimal(38, 13), 0), coalesce(m.neto, 0)),
                    ('clp_observado', coalesce(p.clp_observado::decimal(38, 13), 0), coalesce(m.clp_observado, 0)))
        as x(metrica, piloto, modelo)
),
productos as (
    select p.clase, 'producto', p.producto, x.metrica, x.piloto::varchar, x.modelo::varchar,
           (abs(x.piloto - x.modelo) / nullif(greatest(abs(x.piloto), abs(x.modelo)), 0))::double,
           case when x.piloto = x.modelo then 'coincide' else 'DIFERENTE' end
    from {{ ref('seg_productos') }} as p
    left join {{ ref('mart_mercado_producto') }} as m on m.producto = p.producto and m.corte_tipo = 'anual',
    lateral (values ('ordenes', p.ordenes::decimal(38, 13), coalesce(m.ordenes, 0)::decimal(38, 13)),
                    ('monetarias', p.monetarias::decimal(38, 13), coalesce(m.monetarias, 0)::decimal(38, 13)),
                    ('neto', coalesce(p.neto::decimal(38, 13), 0), coalesce(m.neto, 0)))
        as x(metrica, piloto, modelo)
),
nacional as (
    select 'NACIONAL', 'canal', p.canal, x.metrica, x.piloto::varchar, x.modelo::varchar,
           (abs(x.piloto - x.modelo) / nullif(greatest(abs(x.piloto), abs(x.modelo)), 0))::double,
           case when x.piloto = x.modelo then 'coincide' else 'DIFERENTE' end
    from {{ ref('seg_cobertura_nacional') }} as p
    left join {{ ref('mart_cobertura_nacional') }} as m using (canal),
    lateral (values ('ordenes', p.ordenes::decimal(38, 13), m.ordenes::decimal(38, 13)),
                    ('monetarias', p.monetarias::decimal(38, 13), m.monetarias::decimal(38, 13)),
                    ('lineas', p.lineas::decimal(38, 13), m.lineas::decimal(38, 13)),
                    ('sin_clase', p.sin_clase::decimal(38, 13), m.sin_clase::decimal(38, 13)),
                    ('neto', p.neto::decimal(38, 13), m.neto),
                    ('neto_sin_clase', p.neto_sin_clase::decimal(38, 13), m.neto_sin_clase))
        as x(metrica, piloto, modelo)
)
select * from flotante
union all select * from exacta
union all select * from productos
union all select * from nacional
