-- El alias HMAC del RUT de una OC es el mismo en el modelo y en el piloto de accesibilidad.
select a.orden, a.proveedor_rut_alias as alias_piloto, o.proveedor_rut_alias as alias_modelo
from {{ ref('stg_accesibilidad__ordenes') }} as a
join {{ ref('fct_oc') }} as o using (orden)
where a.proveedor_rut_alias is distinct from o.proveedor_rut_alias
