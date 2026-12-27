SELECT t.rubro, t.clase, t.producto, t.nombre AS categoria,
       d.organismo, d.organismo_nombre, count(DISTINCT d.orden) AS ordenes,
       count(DISTINCT month(d.fecha_envio)) AS meses_activos,
       max(d.fecha_envio) AS ultima_compra, sum(t.neto_monetario) AS neto_ti_clp
FROM {{ ref('ordenes_ti') }} AS t
JOIN {{ ref('demanda_ti') }} AS d USING (orden)
GROUP BY t.rubro, t.clase, t.producto, t.nombre, d.organismo, d.organismo_nombre
