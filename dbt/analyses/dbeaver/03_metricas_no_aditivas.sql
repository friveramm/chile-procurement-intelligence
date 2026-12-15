-- 03 · Métricas no aditivas: lo que pasa si se suman o promedian cortes.

-- Compradores distintos: la suma de los meses cuenta varias veces al mismo organismo.
SELECT
    (SELECT compradores_activos FROM marts.mart_mercado_clase
     WHERE clase = '90101600' AND corte_tipo = 'anual') AS compradores_del_anio,
    (SELECT sum(compradores_activos) FROM marts.mart_mercado_clase
     WHERE clase = '90101600' AND corte_tipo = 'mes') AS suma_de_compradores_mensuales;

-- Mediana: la mediana anual no es el promedio ni la mediana de las medianas mensuales.
SELECT
    (SELECT p50 FROM marts.mart_mercado_clase WHERE clase = '90101600' AND corte_tipo = 'anual') AS mediana_anual,
    (SELECT avg(p50) FROM marts.mart_mercado_clase WHERE clase = '90101600' AND corte_tipo = 'mes') AS promedio_de_medianas,
    (SELECT median(p50) FROM marts.mart_mercado_clase WHERE clase = '90101600' AND corte_tipo = 'mes') AS mediana_de_medianas;

-- HHI: promediar los HHI mensuales no da el HHI anual, porque cambian los actores y sus pesos.
SELECT
    (SELECT prov_clp_hhi FROM marts.mart_mercado_clase WHERE clase = '44103100' AND corte_tipo = 'anual') AS hhi_anual,
    (SELECT avg(prov_clp_hhi) FROM marts.mart_mercado_clase WHERE clase = '44103100' AND corte_tipo = 'mes') AS promedio_hhi_mensual;

-- Lo correcto para un período o combinación: recalcular desde las OC con la función de tabla.
SELECT ordenes, compradores_activos, p50, prov_clp_hhi
FROM metricas_mercado(clase_sel := '90101600', mes_desde := 1, mes_hasta := 3);
