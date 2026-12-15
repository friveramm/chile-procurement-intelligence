-- Reconciliación de la implementación SQL de accesibilidad con el piloto Python (seeds congeladas):
-- anual, mensual y regional para las poblaciones unico, multiple y total.
{%- set metricas = ['solicitudes', 'incompletas', 'n', 'media', 'desv_pob', 'p0', 'p10', 'p25', 'p50', 'p75',
    'p90', 'p95', 'p99', 'p100', 'ric', 'proveedores', 'participaciones', 'uno', 'fraccion_uno',
    'hhi_participacion', 'seleccion_coherente', 'confirmadas', 'confirmacion_sobre_coherentes',
    'activas', 'actividad_sobre_confirmadas', 'valorizadas'] %}
with seeds as (
    select producto, poblacion, 'anual' as corte_tipo, '{{ var("anio") }}' as corte, * exclude (producto, poblacion)
    from {{ ref('acc_anual') }}
    union all by name
    select producto, poblacion, 'mes' as corte_tipo, mes as corte, * exclude (producto, poblacion, mes)
    from {{ ref('acc_mes') }}
    union all by name
    select s.producto, s.poblacion, 'region' as corte_tipo, r.region_codigo as corte, s.* exclude (producto, poblacion, region)
    from {{ ref('acc_region') }} as s
    left join {{ ref('region_etiquetas') }} as r on r.etiqueta = s.region
),
piloto as (
    from (select producto, poblacion, corte_tipo, corte, {{ columnas_double(metricas) }} from seeds)
    unpivot include nulls (piloto for metrica in ({{ metricas | join(', ') }}))
),
modelo as (
    from (select producto, poblacion, corte_tipo, corte, {{ columnas_double(metricas) }} from {{ ref('mart_accesibilidad_producto') }})
    unpivot include nulls (modelo for metrica in ({{ metricas | join(', ') }}))
)
select p.producto, p.poblacion, p.corte_tipo, p.corte, p.metrica,
       p.piloto::varchar as valor_piloto, m.modelo::varchar as valor_modelo,
       abs(p.piloto - m.modelo) / nullif(greatest(abs(p.piloto), abs(m.modelo)), 0) as diferencia_relativa,
       case
           when p.piloto is null and m.modelo is null then 'coincide'
           when p.piloto = m.modelo then 'coincide'
           when abs(p.piloto - m.modelo) <= 1e-10 * greatest(abs(p.piloto), abs(m.modelo)) then 'coincide'
           else 'DIFERENTE'
       end as resultado
from piloto as p
left join modelo as m
    on m.producto = p.producto and m.poblacion = p.poblacion and m.corte_tipo = p.corte_tipo
   and m.corte is not distinct from p.corte and m.metrica = p.metrica
union all
select s.producto, s.poblacion, s.corte_tipo, s.corte, 'neto_vinculado',
       s.neto_vinculado, m.neto_vinculado::varchar,
       (abs(s.neto_vinculado::decimal(38, 13) - m.neto_vinculado)
            / nullif(greatest(abs(s.neto_vinculado::decimal(38, 13)), abs(m.neto_vinculado)), 0))::double,
       case when s.neto_vinculado::decimal(38, 13) is not distinct from m.neto_vinculado then 'coincide' else 'DIFERENTE' end
from seeds as s
left join {{ ref('mart_accesibilidad_producto') }} as m
    on m.producto = s.producto and m.poblacion = s.poblacion and m.corte_tipo = s.corte_tipo
   and m.corte is not distinct from s.corte
