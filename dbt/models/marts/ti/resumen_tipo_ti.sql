SELECT c.tipo_institucional, count(*) AS ordenes, count(DISTINCT d.organismo) AS entidades_activas,
       count(d.comuna_codigo) AS ordenes_con_comuna,
       count(d.neto_ti_clp) AS ordenes_con_neto, sum(d.neto_ti_clp) AS neto_ti_clp,
       avg(d.neto_ti_clp) AS promedio_orden_clp, median(d.neto_ti_clp) AS mediana_orden_clp,
       quantile_disc(d.neto_ti_clp, 0.25) AS p25_orden_clp,
       quantile_disc(d.neto_ti_clp, 0.75) AS p75_orden_clp,
       max(d.neto_ti_clp) AS mayor_orden_clp
FROM {{ ref('demanda_ti') }} AS d JOIN {{ ref('clasificacion_ti') }} AS c USING (organismo)
GROUP BY c.tipo_institucional
