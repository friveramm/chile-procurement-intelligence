-- 09 · Alcance TI del estudio de órdenes de compra de 2025.
CREATE OR REPLACE TEMP VIEW ordenes_ti AS
WITH clases_ti AS (
    SELECT clase, nivel3 AS nombre,
           CASE left(clase, 4)
               WHEN '4323' THEN 'Software'
               WHEN '8111' THEN 'Servicios TI'
               WHEN '4320' THEN 'Hardware'
               WHEN '4321' THEN 'Hardware'
               ELSE 'Redes'
           END AS rubro
    FROM core.dim_clase
    WHERE en_catalogo
      AND (
          left(clase, 4) IN ('4323', '8111', '4320', '4321')
          OR clase IN ('43221700', '43221800', '43222500', '43222600')
      )
),
productos_ti AS (
    SELECT clase, producto, nombre, 'Redes' AS rubro
    FROM core.dim_producto
    WHERE en_catalogo AND producto IN ('26121609')
)
    SELECT ti.rubro, ti.clase, NULL::VARCHAR AS producto, ti.nombre, oc.orden, oc.neto_monetario
    FROM clases_ti AS ti
    LEFT JOIN core.fct_oc_clase AS oc
        ON ti.clase = oc.clase AND oc.en_actividad

    UNION ALL

    SELECT ti.rubro, ti.clase, ti.producto, ti.nombre, oc.orden, oc.neto_monetario
    FROM productos_ti AS ti
    LEFT JOIN core.fct_oc_producto AS oc
        ON ti.producto = oc.producto AND ti.clase = oc.clase AND oc.en_actividad
    WHERE NOT EXISTS (SELECT 1 FROM clases_ti AS c WHERE c.clase = ti.clase);

SELECT
    coalesce(rubro, 'Total TI') AS rubro,
    clase,
    producto,
    nombre,
    count(DISTINCT clase) FILTER (WHERE producto IS NULL) AS clases_catalogo,
    count(DISTINCT clase) FILTER (WHERE producto IS NULL AND orden IS NOT NULL) AS clases_con_compras,
    count(DISTINCT producto) AS productos_por_excepcion,
    count(DISTINCT orden) AS ordenes
FROM ordenes_ti
GROUP BY GROUPING SETS ((), (rubro), (rubro, clase, producto, nombre))
ORDER BY grouping(rubro) DESC, rubro, clase NULLS FIRST, producto NULLS FIRST;
