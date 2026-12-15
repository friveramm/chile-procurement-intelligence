{{ config(materialized=var('materializacion_lineas')) }}
-- Grano: una línea de OC con su clase del catálogo.
-- La clave primaria del catálogo es el producto, por lo que el LEFT JOIN no multiplica líneas
-- (lo comprueba la prueba lineas_conservadas).
select
    l.*,
    c.clase
from {{ ref('stg_chilecompra__oc_lineas') }} as l
left join {{ ref('stg_referencias__catalogo_producto') }} as c using (producto)
