WITH actividad AS (
    SELECT c.tipo_institucional, date_trunc('month', d.fecha_envio)::DATE AS mes,
           count(*) AS ordenes, count(DISTINCT d.organismo) AS entidades_activas,
           count(d.neto_ti_clp) AS ordenes_con_neto, sum(d.neto_ti_clp) AS neto_ti_clp
    FROM {{ ref('demanda_ti') }} AS d JOIN {{ ref('clasificacion_ti') }} AS c USING (organismo)
    GROUP BY ALL
)
SELECT t.tipo_institucional, make_date(2025, m.mes, 1) AS mes,
       coalesce(a.ordenes, 0) AS ordenes, coalesce(a.entidades_activas, 0) AS entidades_activas,
       coalesce(a.ordenes_con_neto, 0) AS ordenes_con_neto, a.neto_ti_clp
FROM {{ ref('resumen_tipo_ti') }} AS t
CROSS JOIN range(1, 13) AS m(mes)
LEFT JOIN actividad AS a ON a.tipo_institucional = t.tipo_institucional
    AND a.mes = make_date(2025, m.mes, 1)
