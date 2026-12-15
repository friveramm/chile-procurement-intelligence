-- 07 · Commercial Accessibility (solo tóner 44103103 y catering 90101603).

-- Resumen anual por población. No sumar unico + multiple + total.
SELECT producto, poblacion, solicitudes, n, p25, p50, p75, round(fraccion_uno, 4) AS fraccion_uno,
       round(hhi_participacion, 2) AS hhi_participacion, seleccion_coherente, confirmadas, neto_vinculado
FROM marts.mart_accesibilidad_producto
WHERE corte_tipo = 'anual'
ORDER BY producto, poblacion;

-- Evolución mensual de la mediana de participantes en la población principal.
SELECT producto, corte AS mes_publicacion, n, p50, round(fraccion_uno, 3) AS fraccion_uno
FROM marts.mart_accesibilidad_producto
WHERE corte_tipo = 'mes' AND poblacion = 'unico'
ORDER BY producto, corte;

-- Organismos con más solicitudes: competencia y demanda AG anual (no se suman entre sí).
SELECT producto, organismo_nombre, solicitudes, p50 AS mediana_participantes, round(fraccion_uno, 3) AS fraccion_uno,
       neto_vinculado, demanda_ag_anual
FROM marts.mart_accesibilidad_organismo
WHERE organismo IS NOT NULL
ORDER BY solicitudes DESC
LIMIT 10;

-- Ausencia de cobertura frente a cero: la accesibilidad no existe para otros productos.
SELECT familia, estado, count(*) AS productos
FROM marts.mart_disponibilidad_metricas
GROUP BY ALL
ORDER BY familia, estado;
