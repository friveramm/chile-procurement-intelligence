-- Consultas sobre los modelos TI publicados por dbt.
CREATE OR REPLACE TEMP VIEW ordenes_ti AS SELECT * FROM marts.ordenes_ti;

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
