SELECT organismo, organismo_nombre, count(*) AS ordenes,
       count(DISTINCT month(fecha_envio)) AS meses_activos,
       max(fecha_envio) AS ultima_compra,
       count(neto_ti_clp) AS ordenes_con_neto,
       sum(neto_ti_clp) AS neto_ti_clp
FROM {{ ref('demanda_ti') }}
GROUP BY organismo, organismo_nombre
