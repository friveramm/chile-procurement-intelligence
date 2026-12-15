-- 02 · Granos: por qué el total de órdenes del mercado no es la suma de las órdenes por clase.

-- Una OC puede contener varias clases: en fct_oc_clase aparece una vez por clase.
SELECT count(*) AS filas_oc_clase, count(DISTINCT orden) AS ordenes_distintas
FROM core.fct_oc_clase
WHERE en_actividad;

-- OC con más clases: el ejemplo concreto de una relación muchos a muchos.
SELECT orden, count(*) AS clases, sum(neto_monetario) AS neto
FROM core.fct_oc_clase
WHERE en_actividad
GROUP BY orden
ORDER BY clases DESC
LIMIT 5;

-- El neto sí es aditivo: cada línea pertenece a una sola clase. Los tres totales coinciden.
SELECT
    (SELECT sum(neto_monetario) FROM core.fct_oc) AS neto_desde_oc,
    (SELECT sum(neto_monetario) FROM core.fct_oc_clase) AS neto_desde_oc_clase,
    (SELECT sum(neto_monetario) FROM core.fct_oc_producto) AS neto_desde_oc_producto;

-- Explosión de una unión mal planteada: unir OC × clase con OC × producto por orden multiplica filas.
SELECT
    (SELECT count(*) FROM core.fct_oc_clase WHERE clase = '44103100') AS filas_correctas,
    (SELECT count(*) FROM core.fct_oc_clase AS c JOIN core.fct_oc_producto AS p USING (orden)
     WHERE c.clase = '44103100') AS filas_tras_union_erronea;
