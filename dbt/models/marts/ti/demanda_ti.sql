WITH neto_ti AS (
    SELECT orden, sum(neto_monetario) AS neto_ti_clp
    FROM {{ ref('ordenes_ti') }}
    WHERE orden IS NOT NULL
    GROUP BY orden
),
cabeceras AS (
    SELECT h.orden, h.organismo, h.unidad, h.region_codigo, h.fecha_envio, h.canal,
           h.periodo, n.neto_ti_clp
    FROM neto_ti AS n
    JOIN {{ ref('fct_oc') }} AS h USING (orden)
),
datos_orden AS (
    SELECT h.orden,
           min(codigo(p.CiudadUnidadCompra))
               FILTER (WHERE regexp_matches(p.CiudadUnidadCompra, '[[:alpha:]]')) AS ciudad,
           min(codigo(p.CodigoLicitacion)) AS licitacion
    FROM cabeceras AS h
    JOIN {{ source('chilecompra', 'ordenes_de_compra') }} AS p
        ON p.Codigo = h.orden AND suffix(p.filename, h.periodo || '.parquet')
    GROUP BY h.orden
    HAVING count(DISTINCT row(codigo(p.CiudadUnidadCompra), codigo(p.CodigoLicitacion))) = 1
),
comunas_cut AS (
    SELECT region_codigo, comuna_codigo, comuna, lower(strip_accents(comuna)) AS clave_comuna
    FROM {{ ref('comunas_cut') }}
),
licitaciones AS (
    SELECT DISTINCT codigo(p.CodigoExterno) AS licitacion,
           codigo(p.CodigoOrganismo) AS organismo, codigo(p.CodigoUnidad) AS unidad,
           r.region_codigo, c.comuna_codigo, c.comuna, c.clave_comuna,
           lower(strip_accents(codigo(p.ComunaUnidad))) AS comuna_publicada
    FROM {{ source('chilecompra', 'licitaciones_ti') }} AS p
    JOIN {{ ref('region_etiquetas') }} AS r ON r.etiqueta = etiqueta_region(p.RegionUnidad)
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
LEFT JOIN {{ ref('dim_organismo') }} AS o USING (organismo)
LEFT JOIN {{ ref('dim_region') }} AS r USING (region_codigo)
LEFT JOIN comuna_licitacion AS l
    ON l.licitacion = d.licitacion AND l.organismo = h.organismo
    AND l.unidad = h.unidad AND l.region_codigo = h.region_codigo
LEFT JOIN comuna_por_ciudad AS c
    ON c.clave_comuna = lower(strip_accents(d.ciudad)) AND c.organismo = h.organismo
    AND c.unidad = h.unidad AND c.region_codigo = h.region_codigo
