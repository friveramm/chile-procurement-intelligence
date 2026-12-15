-- Grano: canal de compra. SE se desagrega por procedencia como en el piloto de segmentación.
select canal, tipo_oc, descripcion from {{ ref('mecanismos') }}
