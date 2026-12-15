-- Grano: solicitud × producto × OC referenciada, con los controles de correspondencia del piloto.
select solicitud, producto, orden, localizada, estado_oc, misma_unidad, mismo_organismo, mismo_proveedor,
       producto_presente, dias, coincide, estricta, compartida, envio_2026
from {{ source('accesibilidad', 'enlaces') }}
