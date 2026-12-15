-- 06 · Buyer y Competitive Intelligence.

-- Principales compradores de catering: monto, regularidad y dependencia del proveedor principal.
SELECT organismo_nombre, ordenes, round(neto / 1e6, 1) AS neto_millones, meses_activos, racha_maxima,
       round(cuota_proveedor_principal, 3) AS cuota_principal, sensibilidad_hhi_proveedores, p50, mediana_publicable
FROM marts.mart_compradores_clase
WHERE clase = '90101600'
ORDER BY neto DESC NULLS LAST
LIMIT 15;

-- Recurrencia: proporción de compradores con OC en dos o más meses, por clase (clases con 30+ compradores).
SELECT clase, count(*) AS compradores, avg(comprador_recurrente::int) AS proporcion_recurrentes
FROM marts.mart_compradores_clase
GROUP BY clase
HAVING count(*) >= 30
ORDER BY proporcion_recurrentes DESC
LIMIT 10;

-- Competencia: clases grandes con concentración de baja sensibilidad a la exclusión de una orden.
SELECT clase, clase_nombre, monetarias, proveedores_activos, round(prov_clp_hhi, 1) AS hhi,
       round(prov_clp_cr5, 3) AS cr5, round(prov_clp_hhi_amplitud_relativa, 3) AS amplitud, prov_clp_hhi_sensibilidad
FROM marts.mart_mercado_clase
WHERE corte_tipo = 'anual' AND monetarias >= 1000
ORDER BY prov_clp_hhi DESC
LIMIT 15;

-- Proveedores seudonimizados: solo se ve el alias, nunca código, RUT ni nombre.
SELECT d.etiqueta, count(*) AS ordenes, sum(f.neto_monetario) AS neto
FROM core.fct_oc_clase AS f
JOIN core.dim_proveedor AS d USING (proveedor_key)
WHERE f.clase = '44103100' AND f.es_monetaria
GROUP BY d.etiqueta
ORDER BY neto DESC
LIMIT 5;
