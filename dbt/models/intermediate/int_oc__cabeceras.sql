-- Grano: una OC. Única implementación de la población de actividad y de la cascada monetaria.
with por_orden as (
    select
        orden,
        any_value(orden_id)               as orden_id,
        any_value(periodo_archivo)        as periodo_archivo,
        any_value(fecha_envio_txt)        as fecha_envio_txt,
        any_value(estado)                 as estado,
        any_value(moneda_oc)              as moneda_oc,
        any_value(bruto_clp_txt)          as bruto_clp_txt,
        any_value(neto_oc_txt)            as neto_oc_txt,
        any_value(organismo_txt)          as organismo_txt,
        any_value(unidad_txt)             as unidad_txt,
        any_value(region_unidad_txt)      as region_unidad_txt,
        any_value(proveedor_key)          as proveedor_key,
        any_value(proveedor_rut_alias)    as proveedor_rut_alias,
        any_value(tipo_oc)                as tipo_oc,
        any_value(procedencia_oc)         as procedencia_oc,
        -- Controles: una cabecera, un archivo e ítems únicos por OC (pruebas en _intermediate.yml).
        count(distinct row(orden_id, fecha_envio_txt, estado, moneda_oc, bruto_clp_txt, neto_oc_txt,
                           organismo_txt, proveedor_key, proveedor_rut_alias, tipo_oc, procedencia_oc,
                           unidad_txt, region_unidad_txt)) as variantes_cabecera,
        count(distinct periodo_archivo)                   as archivos,
        count(*)                                          as lineas,
        count(distinct normalizar(item_txt))              as items_distintos,
        count(*) filter (where normalizar(item_txt) = '') as items_vacios,
        count(*) filter (where clase is distinct from codigo(categoria_publicada_txt)) as lineas_categoria_discordante,
        -- Insumos de la cascada monetaria.
        bool_or(moneda_item <> moneda_oc)                 as monedas_mixtas,
        count(*) filter (where neto_linea is null)        as netos_invalidos,
        sum(neto_linea)                                   as suma_netos,
        min(neto_linea)                                   as minimo_neto,
        count(*) filter (where neto_linea < 0)            as lineas_negativas,
        count(*) filter (where clase is null)             as lineas_sin_clase
    from {{ ref('int_oc__lineas') }}
    group by orden
),
marcada as (
    select
        p.*,
        p.orden_id in (select valor from {{ ref('stg_referencias__oc_excluidas') }} where campo = 'id')
            or p.orden in (select valor from {{ ref('stg_referencias__oc_excluidas') }} where campo = 'codigo') as listada,
        decimal_publicado(p.neto_oc_txt) as neto_oc,
        decimal_bruto(p.bruto_clp_txt)   as bruto_clp
    from por_orden as p
)
select
    m.*,
    try_cast(m.fecha_envio_txt as date)                    as fecha_envio,
    cast(right(m.periodo_archivo, 2) as integer)           as mes,
    codigo(m.organismo_txt)                                as organismo,
    codigo(m.unidad_txt)                                   as unidad,
    r.region_codigo,
    canal_oc(m.tipo_oc, m.procedencia_oc)                  as canal,
    m.estado in {{ lista_estados_actividad() }}            as en_actividad,
    -- reason() de segmentacion/base.py: se asigna el primer motivo que se cumple.
    case
        when m.listada                                  then 'listada'
        when m.bruto_clp is null or m.bruto_clp <= 0    then 'cabecera inválida'
        when m.monedas_mixtas                           then 'monedas inconsistentes'
        when m.moneda_oc <> 'CLP'                       then 'otra moneda'
        when m.netos_invalidos > 0 or m.neto_oc is null then 'incompleta'
        when abs(m.suma_netos - m.neto_oc) > 1          then 'descuadre'
        when m.minimo_neto < 0                          then 'negativa'
        else 'incluida'
    end                                                    as motivo
from marcada as m
left join {{ ref('region_etiquetas') }} as r on r.etiqueta = etiqueta_region(m.region_unidad_txt)
