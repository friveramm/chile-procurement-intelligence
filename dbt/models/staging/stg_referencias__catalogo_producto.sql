-- Grano: código de producto del catálogo ONU de ChileCompra (incluye códigos locales de nueve dígitos).
select producto, clase, nombre from {{ source('referencias', 'catalogo_producto') }}
