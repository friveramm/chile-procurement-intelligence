SELECT rubro, clase, producto, producto_nombre,
       count(DISTINCT orden) AS ordenes,
       count(DISTINCT organismo) AS organismos,
       count(DISTINCT month(fecha_envio)) AS meses_activos,
       count(DISTINCT orden) FILTER (WHERE neto_ti_clp IS NOT NULL) AS ordenes_con_neto,
       sum(neto_ti_clp) AS neto_ti_clp
FROM {{ ref('orden_producto_ti') }}
GROUP BY rubro, clase, producto, producto_nombre
