-- Cada par orden-producto conserva la cantidad de ítems y el neto elegible del hecho validado.
with referencia as (
    select d.orden, d.producto, f.lineas, d.neto_ti_clp as neto
    from {{ ref('detalle_tipo_ti') }} d
    join {{ ref('fct_oc_producto') }} f using (orden, producto)
), detalle as (
    select orden, producto, count(*) as lineas, sum(neto_elegible) as neto
    from {{ ref('lineas_ti') }}
    group by orden, producto
)
select coalesce(r.orden, d.orden) as orden, coalesce(r.producto, d.producto) as producto
from referencia r full outer join detalle d using (orden, producto)
where r.lineas is distinct from d.lineas or r.neto is distinct from d.neto
