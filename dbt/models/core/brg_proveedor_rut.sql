-- Puente muchos a muchos entre el alias del código de proveedor (OC) y el alias del RUT (OC y cotizaciones).
-- En 2025 hay pocos códigos con más de un RUT y pocos RUT con más de un código.
select distinct proveedor_key, rut_alias
from {{ source('privado', 'proveedores_oc') }}
where proveedor_key is not null and rut_alias is not null
