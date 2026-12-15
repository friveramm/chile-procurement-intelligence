-- Grano: solicitud × proveedor participante (alias HMAC del RUT, el mismo de brg_proveedor_rut).
select solicitud, proveedor_rut_alias, marcas, marcas like '%si%' as seleccionado
from {{ ref('stg_accesibilidad__participaciones') }}
