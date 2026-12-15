{#
  Funciones escalares de DuckDB que replican las reglas de texto y número de los pilotos Python.
  Se crean al inicio de cada ejecución (on-run-start) y quedan guardadas en la base, de modo que
  también se pueden usar desde DBeaver. tests/test_funciones.py las compara con Python.
#}
{% macro crear_funciones() %}
-- normalize() del EDA: colapsa espacios y trata los centinelas como vacío.
CREATE OR REPLACE MACRO normalizar(x) AS (
    CASE
        WHEN upper(trim(regexp_replace(x, '\s+', ' ', 'g'))) IN ('', 'NA', 'N/A', 'NULL', '0', '-1', 'NAN') THEN ''
        ELSE trim(regexp_replace(x, '\s+', ' ', 'g'))
    END
);
-- Código normalizado o NULL si falta. Los actores sin código quedan como peso sin identificar.
CREATE OR REPLACE MACRO codigo(x) AS nullif(normalizar(x), '');
-- number() de segmentacion/base.py: coma decimal, notación científica y NULL si no es finito.
-- En 2025 hay como máximo 13 decimales y 12 dígitos enteros por línea.
CREATE OR REPLACE MACRO decimal_publicado(x) AS TRY_CAST(replace(x, ',', '.') AS DECIMAL(38, 13));
-- cents() del EDA solo se usa para exigir un bruto positivo. El bruto llega a 15 decimales.
CREATE OR REPLACE MACRO decimal_bruto(x) AS TRY_CAST(replace(trim(x), ',', '.') AS DECIMAL(38, 15));
-- channel() de segmentacion/base.py.
CREATE OR REPLACE MACRO canal_oc(tipo, procedencia) AS (
    CASE
        WHEN tipo <> 'SE' THEN tipo
        WHEN procedencia = 'Proveniente de licitación pública' THEN 'SE pública'
        WHEN procedencia = 'Proveniente de licitación privada' THEN 'SE privada'
        WHEN procedencia = 'Proveniente de convenio marco' THEN 'SE convenio marco'
        ELSE 'SE otras'
    END
);
-- Etiqueta de región sin espacios repetidos, para unirla con la seed region_etiquetas.
CREATE OR REPLACE MACRO etiqueta_region(x) AS trim(regexp_replace(x, '\s+', ' ', 'g'));
{% endmacro %}
