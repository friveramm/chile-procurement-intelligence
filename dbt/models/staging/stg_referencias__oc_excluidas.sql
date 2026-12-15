-- Grano: valor listado por ChileCompra como OC errónea o con diferencia de moneda (por ID o por código).
select lista, campo, valor from {{ source('referencias', 'oc_excluidas') }}
