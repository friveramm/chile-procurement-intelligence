-- Grano: un ítem publicado de una orden TI. Hereda la elegibilidad monetaria del producto y su OC.
-- Las especificaciones son texto original de ChileCompra y se consultan exclusivamente de forma local.
select
    d.orden,
    d.producto,
    p.IDItem as item,
    codigo(p.CodigoLicitacion) as licitacion,
    nullif(trim(p.Nombre), '') as nombre_orden,
    h.lineas as lineas_orden,
    nullif(trim(p.EspecificacionComprador), '') as especificacion_comprador,
    nullif(trim(p.EspecificacionProveedor), '') as especificacion_proveedor,
    decimal_publicado(p.cantidad) as cantidad,
    nullif(trim(p.UnidadMedida), '') as unidad_medida,
    nullif(trim(p.monedaItem), '') as moneda,
    decimal_publicado(p.precioNeto) as precio_unitario,
    decimal_publicado(p.totalLineaNeto) as neto_publicado,
    case when d.neto_ti_clp is not null then decimal_publicado(p.totalLineaNeto) end as neto_elegible
from {{ ref('detalle_tipo_ti') }} d
join {{ ref('fct_oc_producto') }} f using (orden, producto)
join {{ ref('fct_oc') }} h on h.orden = d.orden
join {{ source('chilecompra', 'ordenes_de_compra') }} p
    on p.Codigo = d.orden and p.codigoProductoONU = d.producto
    and suffix(p.filename, f.periodo || '.parquet')
