WITH alcance AS (
    SELECT DISTINCT rubro, clase, producto FROM {{ ref('ordenes_ti') }}
)
SELECT a.rubro, f.clase, f.producto, p.nombre AS producto_nombre,
       f.orden, d.organismo, d.fecha_envio, f.neto_monetario AS neto_ti_clp
FROM {{ ref('fct_oc_producto') }} AS f
JOIN alcance AS a ON a.clase = f.clase AND (a.producto IS NULL OR a.producto = f.producto)
JOIN {{ ref('dim_producto') }} AS p ON p.clase = f.clase AND p.producto = f.producto
JOIN {{ ref('demanda_ti') }} AS d ON d.orden = f.orden
WHERE f.en_actividad AND p.en_catalogo
