SELECT c.tipo_institucional, d.region_codigo, d.region_nombre, d.comuna_codigo, d.comuna,
       grouping(d.comuna_codigo) = 1 AS total_regional,
       count(*) AS ordenes, count(DISTINCT d.organismo) AS entidades_activas,
       count(d.comuna_codigo) AS ordenes_con_comuna, count(d.neto_ti_clp) AS ordenes_con_neto,
       sum(d.neto_ti_clp) AS neto_ti_clp
FROM {{ ref('demanda_ti') }} AS d JOIN {{ ref('clasificacion_ti') }} AS c USING (organismo)
GROUP BY GROUPING SETS (
    (c.tipo_institucional, d.region_codigo, d.region_nombre),
    (c.tipo_institucional, d.region_codigo, d.region_nombre, d.comuna_codigo, d.comuna)
)
