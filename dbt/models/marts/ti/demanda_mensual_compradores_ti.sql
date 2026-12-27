SELECT date_trunc('month', fecha_envio)::DATE AS mes,
       organismo, organismo_nombre, region_codigo, region_nombre, comuna_codigo, comuna,
       CASE WHEN comuna IS NULL THEN ciudad END AS ciudad_sin_comuna,
       count(*) AS ordenes, count(neto_ti_clp) AS ordenes_con_neto, sum(neto_ti_clp) AS neto_ti_clp
FROM {{ ref('demanda_ti') }}
GROUP BY ALL
