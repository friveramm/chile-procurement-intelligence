-- Grano: clase del catálogo ONU de ChileCompra, más el miembro SIN_CLASIFICAR para líneas sin código válido.
select clase, tipo, nivel1, nivel2, nivel3, rutas > 1 as jerarquia_ambigua, length(clase) = 9 as codigo_local, true as en_catalogo
from {{ ref('stg_referencias__catalogo_clase') }}
union all
select 'SIN_CLASIFICAR', null, null, null, 'Sin clasificar (código de producto 0, casi todo Convenio Marco)', false, false, false
