-- La modalidad semántica conserva cada ítem original y el monto elegible por orden-producto.
with a as (
    select orden, producto, count(*) as lineas, sum(neto_elegible) as neto
    from {{ ref('lineas_ti') }} group by 1, 2
), b as (
    select orden, producto, count(*) as lineas, sum(neto_ti_clp) as neto
    from {{ ref('detalle_lineas_ti') }} group by 1, 2
)
select coalesce(a.orden,b.orden) as orden, coalesce(a.producto,b.producto) as producto
from a full outer join b using (orden,producto)
where a.lineas is distinct from b.lineas or a.neto is distinct from b.neto
