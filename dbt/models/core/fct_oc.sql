{{ config(materialized='view') }}
-- Grano: una OC (todas las enviadas en el año, con su población marcada).
-- Es una vista: proyecta columnas de int_oc__cabeceras sin duplicar 1,8 millones de filas.
select
    orden,
    orden_id,
    periodo_archivo                                  as periodo,
    mes,
    fecha_envio,
    estado,
    en_actividad,
    motivo,
    en_actividad and motivo = 'incluida'             as es_monetaria,
    canal,
    tipo_oc,
    organismo,
    unidad,
    region_codigo,
    proveedor_key,
    proveedor_rut_alias,
    moneda_oc,
    neto_oc,
    suma_netos                                       as neto_lineas_total,
    case when en_actividad and motivo = 'incluida' then suma_netos end as neto_monetario,
    lineas,
    lineas_sin_clase,
    lineas_negativas,
    lineas_negativas > 0                             as orden_con_negativas
from {{ ref('int_oc__cabeceras') }}
