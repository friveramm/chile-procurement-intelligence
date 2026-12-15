-- 05 · Validar personalmente un indicador: HHI de proveedores por neto de la clase 44103100.

-- Paso 1: neto por proveedor (peso de cada actor). Solo OC monetarias de actividad.
WITH pesos AS (
    SELECT proveedor_key, sum(neto_monetario) AS neto
    FROM core.fct_oc_clase
    WHERE clase = '44103100' AND en_actividad AND neto_monetario IS NOT NULL
    GROUP BY proveedor_key
),
-- Paso 2: cuota = neto del proveedor / neto total (función de ventana sin GROUP BY).
cuotas AS (
    SELECT proveedor_key, neto, neto / sum(neto) OVER () AS cuota,
           row_number() OVER (ORDER BY neto DESC) AS rango
    FROM pesos
)
-- Paso 3: HHI = 10.000 × Σ cuota² y CR5 = suma de las cinco mayores cuotas.
SELECT
    10000 * sum(cuota * cuota)                 AS hhi_recalculado,
    sum(cuota) FILTER (WHERE rango <= 5)       AS cr5_recalculado,
    (SELECT prov_clp_hhi FROM marts.mart_mercado_clase WHERE clase = '44103100' AND corte_tipo = 'anual') AS hhi_mart,
    (SELECT prov_clp_cr5 FROM marts.mart_mercado_clase WHERE clase = '44103100' AND corte_tipo = 'anual') AS cr5_mart
FROM cuotas;

-- Sensibilidad: amplitud relativa = (HHI máximo − HHI mínimo al retirar una OC) / HHI.
SELECT clase, prov_clp_hhi, prov_min_sin_una, prov_max_sin_una,
       (prov_max_sin_una - prov_min_sin_una) / prov_clp_hhi AS amplitud_recalculada,
       prov_clp_hhi_amplitud_relativa, prov_clp_hhi_sensibilidad
FROM marts.mart_mercado_clase
WHERE clase IN ('44103100', '90101600') AND corte_tipo = 'anual';

-- Mediana a mano con percentil continuo, comparada con el mart.
SELECT quantile_cont(neto_monetario, 0.5) AS mediana_recalculada,
       (SELECT p50 FROM marts.mart_mercado_clase WHERE clase = '44103100' AND corte_tipo = 'anual') AS mediana_mart
FROM core.fct_oc_clase
WHERE clase = '44103100' AND en_actividad AND neto_monetario IS NOT NULL;
