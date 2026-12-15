-- Grano: clase × organismo comprador, año completo. Responde quién compra, cuánto, con qué
-- regularidad y cuánto depende de su principal proveedor.
{% set base %}
    select
        f.clase, f.organismo,
        f.orden, f.neto_monetario as valor, f.neto_lineas, f.moneda_oc,
        f.proveedor_key, f.orden_con_negativas, f.discrepancias_qp
    from {{ ref('fct_oc_clase') }} as f
    where f.en_actividad and f.organismo is not null
{% endset %}
with metricas as (
    {{ metricas_mercado_sql(base, ['clase', 'organismo']) }}
),
meses as (
    select distinct clase, organismo, mes
    from {{ ref('fct_oc_clase') }}
    where en_actividad and organismo is not null
),
islas as (
    -- Huecos e islas: dentro de una racha de meses consecutivos, mes − número de fila es constante.
    select clase, organismo, mes - row_number() over (partition by clase, organismo order by mes) as isla
    from meses
),
regularidad as (
    select clase, organismo, sum(largo) as meses_activos, max(largo) as racha_maxima
    from (select clase, organismo, isla, count(*) as largo from islas group by all)
    group by all
)
select
    m.clase,
    m.organismo,
    o.nombre                                as organismo_nombre,
    m.ordenes,
    m.monetarias,
    m.neto,
    m.cobertura_oc,
    m.cobertura_neto,
    m.advertencia_cobertura,
    m.proveedores_activos,
    r.meses_activos,
    r.racha_maxima,
    r.meses_activos >= 2                    as comprador_recurrente,
    m.n, m.p25, m.p50, m.p75, m.ric, m.media,
    m.mediana_publicable,
    m.prov_clp_cr1                          as cuota_proveedor_principal,
    m.prov_oc_cr1                           as cuota_proveedor_principal_por_oc,
    m.prov_clp_activos_positivos            as proveedores_con_neto,
    m.prov_clp_hhi                          as hhi_proveedores,
    m.prov_clp_estado_hhi                   as estado_hhi_proveedores,
    m.prov_min_sin_una                      as hhi_proveedores_min_sin_una,
    m.prov_max_sin_una                      as hhi_proveedores_max_sin_una,
    m.prov_clp_hhi_amplitud_relativa        as amplitud_relativa_hhi_proveedores,
    m.prov_clp_hhi_sensibilidad             as sensibilidad_hhi_proveedores
from metricas as m
left join regularidad as r using (clase, organismo)
left join {{ ref('dim_organismo') }} as o using (organismo)
