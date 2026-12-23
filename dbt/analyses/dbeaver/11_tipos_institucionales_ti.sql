-- 11 · Demanda por tipo institucional de 2025. Requiere los scripts 09 y 10.
-- El módulo de reproducción carga directorio_sectores desde el ZIP público.
CREATE OR REPLACE TEMP VIEW clasificacion_ti AS
WITH sectores AS (
    SELECT organismo, count(DISTINCT sector) AS sectores, min(sector) AS sector
    FROM directorio_sectores
    GROUP BY organismo
),
referencia AS (
    SELECT * FROM read_csv('dbt/analyses/referencias/tipos_institucionales_2025.csv', all_varchar = true)
)
SELECT c.organismo, c.organismo_nombre,
       CASE WHEN s.sectores = 1 THEN s.sector END AS sector_publicado,
       coalesce(r.tipo_institucional, CASE
           WHEN s.sectores IS NULL THEN 'Sin sector en el directorio'
           WHEN s.sectores > 1 THEN 'Sector ambiguo'
           WHEN s.sector = 'MUNICIPALIDADES' THEN 'Sector municipal'
           WHEN s.sector = 'SALUD' THEN 'Sector salud'
           WHEN s.sector = 'FFAA' THEN 'Fuerzas Armadas y policías'
           WHEN s.sector = 'OBRAS PÚBLICAS' THEN 'Sector obras públicas'
           WHEN s.sector = 'LEGISLATIVO Y JUDICIAL' THEN 'Sector legislativo y judicial'
           WHEN s.sector = 'GOB. CENTRAL, UNIVERSIDADES' THEN 'Servicios y otros del Gobierno Central'
           WHEN s.sector = 'OTROS' THEN 'Otros del directorio'
           ELSE s.sector
       END) AS tipo_institucional,
       CASE
           WHEN r.organismo IS NOT NULL THEN 'Identificación por código y fuente'
           WHEN s.sectores = 1 THEN 'Sector del directorio'
           ELSE 'Clasificación pendiente'
       END AS evidencia_tipo,
       coalesce(r.fuente_tipo, 'https://transparenciachc.blob.core.windows.net/oc-da/Instituciones_compradoras.zip') AS fuente_tipo
FROM compradores_ti AS c
LEFT JOIN sectores AS s USING (organismo)
LEFT JOIN referencia AS r USING (organismo);

CREATE OR REPLACE TEMP VIEW detalle_tipo_ti AS
SELECT d.orden, d.fecha_envio, d.organismo, d.organismo_nombre, d.unidad, u.nombre AS unidad_nombre,
       c.tipo_institucional, c.evidencia_tipo, c.sector_publicado,
       d.region_codigo, d.region_nombre, d.comuna_codigo, d.comuna, d.evidencia_comuna, d.canal,
       p.rubro, p.clase, p.producto, p.producto_nombre, p.neto_ti_clp
FROM orden_producto_ti AS p
JOIN demanda_ti AS d USING (orden)
JOIN clasificacion_ti AS c ON c.organismo = d.organismo
LEFT JOIN core.dim_unidad_compra AS u ON u.unidad = d.unidad AND u.organismo = d.organismo;

CREATE OR REPLACE TEMP VIEW resumen_tipo_ti AS
SELECT c.tipo_institucional, count(*) AS ordenes, count(DISTINCT d.organismo) AS entidades_activas,
       count(d.comuna_codigo) AS ordenes_con_comuna,
       count(d.neto_ti_clp) AS ordenes_con_neto, sum(d.neto_ti_clp) AS neto_ti_clp,
       avg(d.neto_ti_clp) AS promedio_orden_clp, median(d.neto_ti_clp) AS mediana_orden_clp,
       quantile_disc(d.neto_ti_clp, 0.25) AS p25_orden_clp,
       quantile_disc(d.neto_ti_clp, 0.75) AS p75_orden_clp,
       max(d.neto_ti_clp) AS mayor_orden_clp
FROM demanda_ti AS d JOIN clasificacion_ti AS c USING (organismo)
GROUP BY c.tipo_institucional;

CREATE OR REPLACE TEMP VIEW mensual_tipo_ti AS
WITH actividad AS (
    SELECT c.tipo_institucional, date_trunc('month', d.fecha_envio)::DATE AS mes,
           count(*) AS ordenes, count(DISTINCT d.organismo) AS entidades_activas,
           count(d.neto_ti_clp) AS ordenes_con_neto, sum(d.neto_ti_clp) AS neto_ti_clp
    FROM demanda_ti AS d JOIN clasificacion_ti AS c USING (organismo)
    GROUP BY ALL
)
SELECT t.tipo_institucional, make_date(2025, m.mes, 1) AS mes,
       coalesce(a.ordenes, 0) AS ordenes, coalesce(a.entidades_activas, 0) AS entidades_activas,
       coalesce(a.ordenes_con_neto, 0) AS ordenes_con_neto, a.neto_ti_clp
FROM resumen_tipo_ti AS t
CROSS JOIN range(1, 13) AS m(mes)
LEFT JOIN actividad AS a ON a.tipo_institucional = t.tipo_institucional
    AND a.mes = make_date(2025, m.mes, 1);

CREATE OR REPLACE TEMP VIEW territorial_tipo_ti AS
SELECT c.tipo_institucional, d.region_codigo, d.region_nombre, d.comuna_codigo, d.comuna,
       grouping(d.comuna_codigo) = 1 AS total_regional,
       count(*) AS ordenes, count(DISTINCT d.organismo) AS entidades_activas,
       count(d.comuna_codigo) AS ordenes_con_comuna, count(d.neto_ti_clp) AS ordenes_con_neto,
       sum(d.neto_ti_clp) AS neto_ti_clp
FROM demanda_ti AS d JOIN clasificacion_ti AS c USING (organismo)
GROUP BY GROUPING SETS (
    (c.tipo_institucional, d.region_codigo, d.region_nombre),
    (c.tipo_institucional, d.region_codigo, d.region_nombre, d.comuna_codigo, d.comuna)
);

CREATE OR REPLACE TEMP VIEW productos_tipo_ti AS
SELECT tipo_institucional, rubro, clase, producto, producto_nombre,
       count(DISTINCT orden) AS ordenes, count(DISTINCT organismo) AS entidades_activas,
       count(DISTINCT orden) FILTER (WHERE neto_ti_clp IS NOT NULL) AS ordenes_con_neto,
       sum(neto_ti_clp) AS neto_ti_clp
FROM detalle_tipo_ti
GROUP BY tipo_institucional, rubro, clase, producto, producto_nombre;
