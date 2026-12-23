-- 10 · Demanda TI de 2025. Ejecutar el script 09 en la misma conexión.
-- Las rutas Parquet se resuelven desde la raíz del repositorio.
CREATE OR REPLACE TEMP TABLE demanda_ti AS
WITH neto_ti AS (
    SELECT orden, sum(neto_monetario) AS neto_ti_clp
    FROM ordenes_ti
    WHERE orden IS NOT NULL
    GROUP BY orden
),
cabeceras AS (
    SELECT h.orden, h.organismo, h.unidad, h.region_codigo, h.fecha_envio, h.canal,
           h.periodo, n.neto_ti_clp
    FROM neto_ti AS n
    JOIN core.fct_oc AS h USING (orden)
),
datos_orden AS (
    SELECT h.orden,
           min(codigo(p.CiudadUnidadCompra))
               FILTER (WHERE regexp_matches(p.CiudadUnidadCompra, '[[:alpha:]]')) AS ciudad,
           min(codigo(p.CodigoLicitacion)) AS licitacion
    FROM cabeceras AS h
    JOIN read_parquet('data/raw/chilecompra/ordenes_de_compra/2025-*.parquet', filename = true) AS p
        ON p.Codigo = h.orden AND suffix(p.filename, h.periodo || '.parquet')
    GROUP BY h.orden
    HAVING count(DISTINCT row(codigo(p.CiudadUnidadCompra), codigo(p.CodigoLicitacion))) = 1
),
comunas_cut AS (
    SELECT region_codigo, comuna_codigo, comuna, lower(strip_accents(comuna)) AS clave_comuna
    FROM read_csv('dbt/analyses/referencias/comunas_cut.csv', all_varchar = true)
),
licitaciones AS (
    SELECT DISTINCT codigo(p.CodigoExterno) AS licitacion,
           codigo(p.CodigoOrganismo) AS organismo, codigo(p.CodigoUnidad) AS unidad,
           r.region_codigo, c.comuna_codigo, c.comuna, c.clave_comuna,
           lower(strip_accents(codigo(p.ComunaUnidad))) AS comuna_publicada
    FROM read_parquet('data/raw/chilecompra/licitaciones/2025-*.parquet') AS p
    JOIN referencias.region_etiquetas AS r ON r.etiqueta = etiqueta_region(p.RegionUnidad)
    LEFT JOIN comunas_cut AS c ON c.region_codigo = r.region_codigo
        AND c.clave_comuna = lower(strip_accents(codigo(p.ComunaUnidad)))
    SEMI JOIN cabeceras AS h ON h.organismo = codigo(p.CodigoOrganismo)
        AND h.unidad = codigo(p.CodigoUnidad) AND h.region_codigo = r.region_codigo
    WHERE codigo(p.ComunaUnidad) IS NOT NULL
),
comuna_licitacion AS (
    SELECT licitacion, organismo, unidad, region_codigo,
           min(comuna_codigo) AS comuna_codigo, min(comuna) AS comuna
    FROM licitaciones
    GROUP BY licitacion, organismo, unidad, region_codigo
    HAVING count(DISTINCT comuna_publicada) = 1 AND count(comuna_codigo) = count(*)
),
comuna_por_ciudad AS (
    SELECT DISTINCT organismo, unidad, region_codigo, clave_comuna, comuna_codigo, comuna
    FROM licitaciones
    WHERE comuna_codigo IS NOT NULL
)
SELECT h.orden, h.organismo, o.nombre AS organismo_nombre, h.unidad,
       h.region_codigo, r.region_nombre, d.ciudad,
       coalesce(l.comuna_codigo, c.comuna_codigo) AS comuna_codigo,
       coalesce(l.comuna, c.comuna) AS comuna,
       CASE
           WHEN l.comuna IS NOT NULL THEN 'Licitación vinculada'
           WHEN c.comuna IS NOT NULL THEN 'Ciudad corroborada por la misma unidad'
           ELSE 'Sin comuna verificada'
       END AS evidencia_comuna,
       h.fecha_envio, h.canal, h.neto_ti_clp
FROM cabeceras AS h
LEFT JOIN datos_orden AS d USING (orden)
LEFT JOIN core.dim_organismo AS o USING (organismo)
LEFT JOIN core.dim_region AS r USING (region_codigo)
LEFT JOIN comuna_licitacion AS l
    ON l.licitacion = d.licitacion AND l.organismo = h.organismo
    AND l.unidad = h.unidad AND l.region_codigo = h.region_codigo
LEFT JOIN comuna_por_ciudad AS c
    ON c.clave_comuna = lower(strip_accents(d.ciudad)) AND c.organismo = h.organismo
    AND c.unidad = h.unidad AND c.region_codigo = h.region_codigo;

-- Ranking nacional por organismo. Un organismo puede operar en varias regiones y comunas.
CREATE OR REPLACE TEMP VIEW compradores_ti AS
SELECT organismo, organismo_nombre, count(*) AS ordenes,
       count(DISTINCT month(fecha_envio)) AS meses_activos,
       max(fecha_envio) AS ultima_compra,
       count(neto_ti_clp) AS ordenes_con_neto,
       sum(neto_ti_clp) AS neto_ti_clp
FROM demanda_ti
GROUP BY organismo, organismo_nombre;

CREATE OR REPLACE TEMP VIEW compradores_categoria_ti AS
SELECT t.rubro, t.clase, t.producto, t.nombre AS categoria,
       d.organismo, d.organismo_nombre, count(DISTINCT d.orden) AS ordenes,
       count(DISTINCT month(d.fecha_envio)) AS meses_activos,
       max(d.fecha_envio) AS ultima_compra, sum(t.neto_monetario) AS neto_ti_clp
FROM ordenes_ti AS t
JOIN demanda_ti AS d USING (orden)
GROUP BY t.rubro, t.clase, t.producto, t.nombre, d.organismo, d.organismo_nombre;

CREATE OR REPLACE TEMP VIEW orden_producto_ti AS
WITH alcance AS (
    SELECT DISTINCT rubro, clase, producto FROM ordenes_ti
)
SELECT a.rubro, f.clase, f.producto, p.nombre AS producto_nombre,
       f.orden, d.organismo, d.fecha_envio, f.neto_monetario AS neto_ti_clp
FROM core.fct_oc_producto AS f
JOIN alcance AS a ON a.clase = f.clase AND (a.producto IS NULL OR a.producto = f.producto)
JOIN core.dim_producto AS p ON p.clase = f.clase AND p.producto = f.producto
JOIN demanda_ti AS d ON d.orden = f.orden
WHERE f.en_actividad AND p.en_catalogo;

CREATE OR REPLACE TEMP VIEW productos_ti AS
SELECT rubro, clase, producto, producto_nombre,
       count(DISTINCT orden) AS ordenes,
       count(DISTINCT organismo) AS organismos,
       count(DISTINCT month(fecha_envio)) AS meses_activos,
       count(DISTINCT orden) FILTER (WHERE neto_ti_clp IS NOT NULL) AS ordenes_con_neto,
       sum(neto_ti_clp) AS neto_ti_clp
FROM orden_producto_ti
GROUP BY rubro, clase, producto, producto_nombre;

CREATE OR REPLACE TEMP VIEW ubicacion_compradores_ti AS
SELECT organismo, organismo_nombre, region_codigo, region_nombre, comuna_codigo, comuna,
       CASE WHEN comuna IS NULL THEN ciudad END AS ciudad_sin_comuna,
       count(*) AS ordenes, sum(neto_ti_clp) AS neto_ti_clp
FROM demanda_ti
GROUP BY ALL;

CREATE OR REPLACE TEMP VIEW demanda_mensual_ti AS
SELECT date_trunc('month', fecha_envio)::DATE AS mes, count(*) AS ordenes,
       count(neto_ti_clp) AS ordenes_con_neto, sum(neto_ti_clp) AS neto_ti_clp
FROM demanda_ti
GROUP BY mes;

CREATE OR REPLACE TEMP VIEW demanda_mensual_compradores_ti AS
SELECT date_trunc('month', fecha_envio)::DATE AS mes,
       organismo, organismo_nombre, region_codigo, region_nombre, comuna_codigo, comuna,
       CASE WHEN comuna IS NULL THEN ciudad END AS ciudad_sin_comuna,
       count(*) AS ordenes, count(neto_ti_clp) AS ordenes_con_neto, sum(neto_ti_clp) AS neto_ti_clp
FROM demanda_ti
GROUP BY ALL;

SELECT * FROM compradores_ti ORDER BY ordenes DESC, organismo;
SELECT * FROM compradores_ti ORDER BY neto_ti_clp DESC NULLS LAST, organismo;
SELECT * FROM compradores_categoria_ti ORDER BY rubro, clase, producto, ordenes DESC, organismo;
SELECT * FROM productos_ti ORDER BY ordenes DESC, producto;
SELECT * FROM productos_ti ORDER BY neto_ti_clp DESC NULLS LAST, producto;
SELECT * FROM ubicacion_compradores_ti ORDER BY organismo, ordenes DESC, region_codigo, comuna, ciudad_sin_comuna;
SELECT region_codigo, region_nombre, count(*) AS ordenes, sum(neto_ti_clp) AS neto_ti_clp
FROM demanda_ti GROUP BY ALL ORDER BY ordenes DESC, region_codigo;
SELECT region_codigo, region_nombre, comuna_codigo, comuna, count(*) AS ordenes, sum(neto_ti_clp) AS neto_ti_clp
FROM demanda_ti GROUP BY ALL ORDER BY ordenes DESC, region_codigo, comuna;
SELECT * FROM demanda_mensual_ti ORDER BY mes;
SELECT * FROM demanda_mensual_compradores_ti ORDER BY mes, organismo, region_codigo, comuna, ciudad_sin_comuna;
