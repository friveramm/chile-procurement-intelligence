SELECT date_trunc('month', fecha_envio)::DATE AS mes, count(*) AS ordenes,
       count(neto_ti_clp) AS ordenes_con_neto, sum(neto_ti_clp) AS neto_ti_clp
FROM {{ ref('demanda_ti') }}
GROUP BY mes
