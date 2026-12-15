-- Grano: código de producto. Catálogo completo más los códigos observados fuera del catálogo.
with observados as (
    select distinct producto from {{ ref('int_oc__lineas') }} where clase is null
)
select producto, clase, nombre, length(producto) = 9 as codigo_local, true as en_catalogo
from {{ ref('stg_referencias__catalogo_producto') }}
union all
select producto, 'SIN_CLASIFICAR', 'Código observado fuera del catálogo', false, false
from observados
