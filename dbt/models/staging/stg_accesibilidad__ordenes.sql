-- Grano: OC usada por el piloto de accesibilidad (referenciadas y AG de los productos en 2025).
select orden, cast(enviada as date) as fecha_envio, estado, unidad, organismo,
       proveedor as proveedor_rut_alias, tipo as tipo_oc, filtro as motivo
from {{ source('accesibilidad', 'ordenes') }}
