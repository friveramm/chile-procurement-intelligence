-- Una fila por proveedor_key HMAC de las OC TI. Nunca se publican códigos ni RUT originales.
with ordenes as (
    select distinct f.orden, f.periodo, f.proveedor_key
    from {{ ref('detalle_tipo_ti') }} d
    join {{ ref('fct_oc') }} f using (orden)
    where f.proveedor_key is not null
), nombres as (
    select distinct h.proveedor_key, nullif(trim(replace(p.NombreProveedor, '&amp;', '&')), '') as nombre
    from ordenes h
    join {{ source('chilecompra', 'ordenes_de_compra') }} p
        on p.Codigo = h.orden and suffix(p.filename, h.periodo || '.parquet')
), consistencia as (
    select proveedor_key,
           count(distinct upper(regexp_replace(nombre, '\s+', ' ', 'g'))) as nombres_distintos,
           min(nombre) as nombre,
           bool_and({{ denominacion_empresa_ti('nombre') }}) as denominacion_consistente
    from nombres group by proveedor_key
), mapa as (
    select distinct p.proveedor_key, p.codigo_proveedor,
           regexp_replace(upper(p.rut_sucursal), '[^0-9K]', '', 'g') as rut_normalizado
    from {{ source('privado', 'proveedores_oc') }} p
    join consistencia c using (proveedor_key)
    where not coalesce(c.denominacion_consistente and c.nombres_distintos = 1, false)
), nombres_licitacion as (
    select distinct m.proveedor_key, nullif(trim(l.RazonSocialProveedor), '') as nombre
    from mapa m
    join {{ source('chilecompra', 'licitaciones_ti') }} l
        on l.CodigoProveedor = m.codigo_proveedor
        and regexp_replace(upper(l.RutProveedor), '[^0-9K]', '', 'g') = m.rut_normalizado
    where regexp_matches(m.rut_normalizado, '^[0-9]{7,8}[0-9K]$')
), empresas_licitacion as (
    select proveedor_key, min(nombre) as nombre_empresa
    from nombres_licitacion
    where nombre is not null
    group by proveedor_key
    having count(distinct upper(regexp_replace(nombre, '\s+', ' ', 'g'))) = 1
        and bool_and({{ denominacion_empresa_ti('nombre') }})
)
select c.proveedor_key,
       'P-' || left(c.proveedor_key, 10) as etiqueta,
       coalesce(case when c.nombres_distintos = 1 then v.nombre_empresa end,
                case when c.nombres_distintos = 1 and c.denominacion_consistente then c.nombre end,
                l.nombre_empresa) as nombre_empresa,
       case
           when c.nombres_distintos = 1 and v.nombre_empresa is not null then 'Denominación corroborada en Mercado Público'
           when c.nombres_distintos = 1 and c.denominacion_consistente then 'Denominación empresarial publicada'
           when l.nombre_empresa is not null then 'Razón social en licitación · código y RUT coincidentes'
           when c.nombres_distintos > 1 then 'Alias · nombres divergentes'
           else 'Alias · denominación no corroborada'
       end as evidencia_vendedor,
       case when c.nombres_distintos = 1 then v.fuente_empresa end as fuente_vendedor
from consistencia c
left join empresas_licitacion l using (proveedor_key)
left join {{ ref('empresas_ti_verificadas') }} v
    on upper(regexp_replace(c.nombre, '\s+', ' ', 'g')) = v.nombre_publicado
