-- Grano: producto × familia de métricas. Distingue ausencia de cobertura de un valor cero.
--   fuera_de_alcance: el producto no se analizó con esa fuente (no mostrar ningún número)
--   soporte_insuficiente: hay casos, pero bajo el umbral de publicación
--   no_valido: la métrica no está definida matemáticamente en este corte
--   disponible: se puede mostrar con su n y sus advertencias
with mercado as (
    select * from {{ ref('mart_mercado_producto') }} where corte_tipo = 'anual'
),
acc as (
    select producto, n from {{ ref('mart_accesibilidad_producto') }}
    where corte_tipo = 'anual' and poblacion = 'unico'
)
select producto, 'mercado_totales' as familia, 'disponible' as estado, ordenes as soporte from mercado
union all
select producto, 'mercado_mediana', case when mediana_publicable then 'disponible' else 'soporte_insuficiente' end, n from mercado
union all
select producto, 'mercado_concentracion',
       case when prov_clp_estado_hhi in ('Válido', 'Un solo actor') then 'disponible' else 'no_valido' end,
       prov_clp_activos_positivos
from mercado
union all
select m.producto, 'accesibilidad',
       case when a.producto is null then 'fuera_de_alcance'
            when a.n >= {{ var('umbral_mediana_n') }} then 'disponible'
            else 'soporte_insuficiente' end,
       a.n
from mercado as m
left join acc as a using (producto)
