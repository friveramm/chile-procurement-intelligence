-- Grano: una línea de OC. Solo renombra, tipa y seudonimiza.
-- La seudonimización ocurre aquí: código, RUT y nombre del proveedor no salen de esta vista.
with lineas as (
    select * from {{ source('chilecompra', 'ordenes_de_compra') }}
),
alias as (
    select codigo_proveedor, rut_sucursal, proveedor_key, rut_alias
    from {{ source('privado', 'proveedores_oc') }}
)
select
    l.Codigo                                                   as orden,
    l.ID                                                       as orden_id,
    regexp_extract(l.filename, '(\d{4}-\d{2})\.parquet$', 1)   as periodo_archivo,
    l.FechaEnvio                                               as fecha_envio_txt,
    l.Estado                                                   as estado,
    l.TipoMonedaOC                                             as moneda_oc,
    l.MontoTotalOC_PesosChilenos                               as bruto_clp_txt,
    l.TotalNetoOC                                              as neto_oc_txt,
    l.CodigoOrganismoPublico                                   as organismo_txt,
    l.OrganismoPublico                                         as organismo_nombre,
    l.CodigoUnidadCompra                                       as unidad_txt,
    l.UnidadCompra                                             as unidad_nombre,
    l.RegionUnidadCompra                                       as region_unidad_txt,
    a.proveedor_key,
    a.rut_alias                                                as proveedor_rut_alias,
    l.CodigoAbreviadoTipoOC                                    as tipo_oc,
    l.ProcedenciaOC                                            as procedencia_oc,
    l.IDItem                                                   as item_txt,
    l.codigoProductoONU                                        as producto,
    l.codigoCategoria                                          as categoria_publicada_txt,
    l.monedaItem                                               as moneda_item,
    l.totalLineaNeto                                           as neto_linea_txt,
    decimal_publicado(l.totalLineaNeto)                        as neto_linea,
    decimal_publicado(l.cantidad)                              as cantidad,
    decimal_publicado(l.precioNeto)                            as precio
from lineas as l
left join alias as a
    on a.codigo_proveedor = l.CodigoProveedor
   and a.rut_sucursal = l.RutSucursal
