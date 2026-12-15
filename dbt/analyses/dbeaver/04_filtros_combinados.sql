-- 04 · Filtros combinados con metricas_mercado(). Todos los parámetros son opcionales:
--   clase_sel, producto_sel, mes_desde, mes_hasta, region_sel (código CUT), organismo_sel, unidad_sel, canal_sel
-- Sin clase ni producto, cada OC aporta su total. Las métricas se recalculan desde las OC filtradas.

-- Catering en la Región de Valparaíso por Compra Ágil durante el segundo semestre.
SELECT ordenes, monetarias, neto, compradores_activos, proveedores_activos,
       p25, p50, p75, mediana_publicable,
       prov_clp_hhi, prov_min_sin_una, prov_max_sin_una, prov_clp_hhi_sensibilidad,
       advertencia_cobertura
FROM metricas_mercado(producto_sel := '90101603', region_sel := '05', canal_sel := 'AG', mes_desde := 7, mes_hasta := 12);

-- Todo lo que compró un organismo en marzo, sin filtrar clase.
SELECT ordenes, neto, proveedores_activos, prov_clp_cr1, prov_clp_hhi
FROM metricas_mercado(organismo_sel := '111870', mes_desde := 3, mes_hasta := 3);

-- Códigos de región y canales disponibles para los filtros.
FROM core.dim_region ORDER BY orden_norte_sur;
FROM core.dim_mecanismo;

-- Accesibilidad con filtros: tóner, población principal, Región Metropolitana.
SELECT producto, solicitudes, n, p50, fraccion_uno, hhi_participacion, confirmacion_sobre_coherentes
FROM metricas_accesibilidad(producto_sel := '44103103', region_sel := '13');
