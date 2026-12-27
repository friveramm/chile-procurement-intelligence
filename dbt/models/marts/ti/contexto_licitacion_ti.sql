-- Una fila por licitación, organismo, unidad y producto. Las ofertas repetidas se deduplican.
with claves as (
    select distinct l.licitacion, d.organismo, d.unidad
    from {{ ref('lineas_ti') }} l
    join {{ ref('detalle_tipo_ti') }} d using (orden, producto)
    where l.licitacion is not null
), textos as (
    select distinct c.licitacion, c.organismo, c.unidad,
           nullif(p.CodigoProductoONU, '') as producto,
           nullif(trim(p.Nombre), '') as nombre_licitacion,
           lower(strip_accents(coalesce(p.Nombre, ''))) as titulo,
           lower(strip_accents(coalesce(p."Nombre linea Adquisicion", '') || ' ' || coalesce(p."Descripcion linea Adquisicion", ''))) as descripcion
    from claves c
    join {{ source('chilecompra', 'licitaciones_ti') }} p
        on p.CodigoExterno = c.licitacion
        and p.CodigoOrganismo = c.organismo
        and p.CodigoUnidad = c.unidad
), senales as (
    select *, {{ senales_naturaleza('titulo') }} as st, {{ senales_naturaleza('descripcion') }} as sd
    from textos
), clasificaciones as (
    select *, {{ categoria_naturaleza('st') }} as ct, {{ categoria_naturaleza('sd') }} as cd
    from senales
), licitacion as (
    select licitacion, organismo, unidad,
           count(distinct coalesce(producto, '__sin_codigo__')) as productos,
           count(distinct nombre_licitacion) as titulos,
           min(nombre_licitacion) as nombre_licitacion,
           count(distinct ct) filter (where ct <> 'Sin evidencia suficiente') as categorias_titulo,
           min(ct) filter (where ct <> 'Sin evidencia suficiente') as categoria_titulo
    from clasificaciones group by 1,2,3
), producto as (
    select licitacion, organismo, unidad, producto,
           count(distinct cd) filter (where cd <> 'Sin evidencia suficiente') as categorias_linea,
           min(cd) filter (where cd <> 'Sin evidencia suficiente') as categoria_linea
    from clasificaciones where producto is not null group by 1,2,3,4
)
select p.licitacion, p.organismo, p.unidad, p.producto,
       case when l.titulos = 1 then l.nombre_licitacion end as nombre_licitacion,
       case
           when p.categorias_linea > 1 then 'Mixta o ambigua'
           when p.categorias_linea = 1 and l.productos = 1 and l.categorias_titulo = 1
                and p.categoria_linea <> l.categoria_titulo then 'Mixta o ambigua'
           when p.categorias_linea = 1 then p.categoria_linea
           when l.productos = 1 and l.titulos = 1 and l.categorias_titulo = 1 then l.categoria_titulo
           else 'Sin evidencia suficiente'
       end as naturaleza_licitacion,
       case when p.categorias_linea > 0 then 'Descripción del producto en licitación vinculada'
            when l.productos = 1 and l.titulos = 1 and l.categorias_titulo = 1 then 'Título de licitación vinculada de un producto'
            else 'Sin señal explícita' end as evidencia_licitacion
from producto p join licitacion l using (licitacion, organismo, unidad)
