-- Grano: región de Chile (código CUT). Representa la región de la unidad compradora, no el lugar de entrega.
select region_codigo, region_nombre, orden_norte_sur from {{ ref('regiones') }}
