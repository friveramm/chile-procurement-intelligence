-- Grano: proveedor de OC identificado por el alias HMAC de su código (mismo actor que el piloto de segmentación).
-- No contiene código, RUT ni nombre. `etiqueta` es una forma corta del alias para leer resultados.
select
    proveedor_key,
    'P-' || left(proveedor_key, 10)                  as etiqueta,
    count(distinct rut_alias)                        as ruts_asociados
from {{ source('privado', 'proveedores_oc') }}
where proveedor_key is not null
group by proveedor_key
