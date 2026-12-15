-- Grano: solicitud × producto de interés, con resultado y neto vinculado del piloto.
select solicitud, producto, poblacion, resultado, horizonte, localizada, confirmada, activa,
       neto::decimal(38, 13) as neto_vinculado, posterior as confirmada_en_2026
from {{ source('accesibilidad', 'cohortes') }}
