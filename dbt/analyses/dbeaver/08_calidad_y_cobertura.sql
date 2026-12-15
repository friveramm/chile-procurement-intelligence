-- 08 · Data Quality & Methodology.

-- Población de actividad por canal y primer motivo de exclusión.
SELECT canal, motivo, sum(ordenes) AS ordenes
FROM marts.mart_exclusiones
GROUP BY ALL
ORDER BY canal, ordenes DESC;

-- Convenio Marco sin clasificar: neto que no se asigna a ninguna clase.
SELECT canal, ordenes, monetarias, sin_clase AS lineas_sin_clase, neto, neto_sin_clase,
       round(neto_sin_clase / neto, 4) AS proporcion_sin_clase
FROM marts.mart_cobertura_nacional
ORDER BY neto DESC;

-- Clases con advertencia de cobertura (visible, no excluyente).
SELECT clase, clase_nombre, monetarias, round(cobertura_neto, 3) AS cobertura_neto, advertencia_cobertura
FROM marts.mart_mercado_clase
WHERE corte_tipo = 'anual' AND advertencia_cobertura IS NOT NULL
ORDER BY monetarias DESC;

-- Resultados de las auditorías de reconciliación con los pilotos.
SELECT 'segmentación' AS auditoria, resultado, count(*) FROM auditoria.audit_reconciliacion_segmentacion GROUP BY ALL
UNION ALL
SELECT 'accesibilidad', resultado, count(*) FROM auditoria.audit_reconciliacion_accesibilidad GROUP BY ALL
UNION ALL
SELECT 'demanda AG', resultado, count(*) FROM auditoria.audit_cruce_demanda_ag GROUP BY ALL;
