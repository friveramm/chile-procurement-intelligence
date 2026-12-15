-- Grano: solicitud × proveedor (alias HMAC del RUT). Un proveedor cuenta una vez por solicitud.
select solicitud, proveedor as proveedor_rut_alias, marcas from {{ source('accesibilidad', 'participaciones') }}
