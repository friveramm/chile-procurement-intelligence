-- Grano: producto × organismo del piloto. Se usa para contrastar la demanda AG anual.
select producto, organismo, oc_ag_2025, demanda_ag_2025::decimal(38, 13) as demanda_ag_2025
from {{ source('accesibilidad', 'organismo') }}
