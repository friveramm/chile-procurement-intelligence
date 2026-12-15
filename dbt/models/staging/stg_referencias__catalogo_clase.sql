-- Grano: clase (IDCategoria). `rutas` > 1 indica etiquetas jerárquicas ambiguas en el catálogo.
select clase, rutas, tipo, nivel1, nivel2, nivel3 from {{ source('referencias', 'catalogo_clase') }}
