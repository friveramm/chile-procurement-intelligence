"""Evidencia para elegir umbrales de publicación por clase (OC 2025, base analítica publicada).

Las OC no son una muestra aleatoria sino el registro publicado completo. Por eso no se usan
intervalos de confianza muestrales. Se mide la estabilidad ante el retiro de una sola orden,
con la misma lógica del rango de influencia del piloto, y se usan cotas aritméticas.
"""
import duckdb

from chile_procurement.warehouse.construir import PUBLICADA

CLASES = """
CREATE TEMP TABLE clases AS
WITH m AS (
    SELECT * FROM marts.mart_mercado_clase WHERE corte_tipo = 'anual' AND clase <> 'SIN_CLASIFICAR'
),
ordenados AS (
    SELECT clase, neto_monetario AS valor,
           row_number() OVER (PARTITION BY clase ORDER BY neto_monetario) AS i,
           count(*) OVER (PARTITION BY clase) AS n
    FROM core.fct_oc_clase
    WHERE en_actividad AND neto_monetario IS NOT NULL AND clase <> 'SIN_CLASIFICAR'
),
centro AS (
    SELECT clase, any_value(n) AS n,
           max(valor) FILTER (WHERE i = n // 2)     AS v_m,
           max(valor) FILTER (WHERE i = n // 2 + 1) AS v_m1,
           max(valor) FILTER (WHERE i = n // 2 + 2) AS v_m2
    FROM ordenados GROUP BY clase
),
mediana AS (
    -- Rango de medianas posibles al retirar una orden, relativo a la mediana.
    -- n impar = 2m + 1: de (v_m + v_m+1)/2 a (v_m+1 + v_m+2)/2. n par = 2m: de v_m a v_m+1.
    SELECT clase,
           CASE WHEN n < 3 THEN NULL
                WHEN n % 2 = 1 THEN ((v_m1 + v_m2) / 2 - (v_m + v_m1) / 2) / nullif(v_m1, 0)
                ELSE (v_m1 - v_m) / nullif((v_m + v_m1) / 2, 0)
           END::DOUBLE AS sens_mediana
    FROM centro
)
SELECT m.clase, m.monetarias AS n, m.neto, m.cobertura_neto,
       m.prov_clp_activos_positivos AS prov, m.comp_clp_activos_positivos AS comp,
       m.prov_clp_hhi_amplitud_relativa AS sens_hhi,
       d.sens_mediana
FROM m
LEFT JOIN mediana AS d ON d.clase = m.clase
"""

TRAMOS = """
SELECT CASE WHEN n < 12 THEN '1–11' WHEN n < 30 THEN '12–29' WHEN n < 50 THEN '30–49'
            WHEN n < 100 THEN '50–99' WHEN n < 200 THEN '100–199' WHEN n < 500 THEN '200–499'
            WHEN n < 1000 THEN '500–999' ELSE '1000+' END AS oc_monetarias,
       count(*) AS clases,
       round(100 * median(sens_mediana), 1)              AS mediana_p50_pct,
       round(100 * quantile_cont(sens_mediana, 0.9), 1)  AS mediana_p90_pct,
       round(100 * median(sens_hhi), 1)                  AS hhi_p50_pct,
       round(100 * quantile_cont(sens_hhi, 0.9), 1)      AS hhi_p90_pct
FROM clases WHERE n > 0
GROUP BY ALL ORDER BY min(n)
"""


def share(con, condition):
    return con.execute(f"""SELECT count(*), round(100 * sum(neto) / (SELECT sum(neto) FROM clases), 2)
                           FROM clases WHERE {condition}""").fetchall()[0]


def main():
    con = duckdb.connect(PUBLICADA, read_only=True, config={"memory_limit": "1GB", "threads": 2})
    con.execute(CLASES)
    print("1. Sensibilidad relativa al retirar una OC, entre clases (P50 y P90 de las clases del tramo)")
    print(con.sql(TRAMOS))
    print("2. Clases y % del neto clasificado que cumplen n OC monetarias y k proveedores y k compradores con peso > 0")
    for n in (1, 12, 30, 50, 100, 200, 500, 1000):
        cells = [share(con, f"n >= {n} AND prov >= {k} AND comp >= {k}") for k in (1, 2, 3, 5, 10)]
        print(f"   n >= {n:<5}" + "".join(f"  k>={k}: {c:>4} ({p:5.2f} %)" for k, (c, p) in zip((1, 2, 3, 5, 10), cells)))
    print("3. HHI de proveedores estable: rango de influencia <= s del HHI (clases con n >= 30 y k >= 3)")
    for s in (0.1, 0.2, 0.3, 0.5):
        c, p = share(con, f"n >= 30 AND prov >= 3 AND comp >= 3 AND sens_hhi <= {s}")
        print(f"   s = {s:.0%}: {c} clases, {p} % del neto")
    print("4. Cobertura neta por clase")
    print(con.sql("""SELECT count(*) FILTER (WHERE cobertura_neto < 0.9) AS bajo_90,
                            count(*) FILTER (WHERE cobertura_neto < 0.95) AS bajo_95,
                            count(*) FILTER (WHERE cobertura_neto IS NULL) AS no_evaluable,
                            round(100 * quantile_cont(cobertura_neto, 0.05), 2) AS p5_pct
                     FROM clases WHERE n > 0"""))


if __name__ == "__main__":
    main()
