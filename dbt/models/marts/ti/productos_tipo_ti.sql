SELECT tipo_institucional, rubro, clase, producto, producto_nombre,
       count(DISTINCT orden) AS ordenes, count(DISTINCT organismo) AS entidades_activas,
       count(DISTINCT orden) FILTER (WHERE neto_ti_clp IS NOT NULL) AS ordenes_con_neto,
       sum(neto_ti_clp) AS neto_ti_clp
FROM {{ ref('detalle_tipo_ti') }}
GROUP BY tipo_institucional, rubro, clase, producto, producto_nombre
