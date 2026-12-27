-- Consultas sobre los modelos TI publicados por dbt.
CREATE OR REPLACE TEMP VIEW demanda_ti AS SELECT * FROM marts.demanda_ti;

CREATE OR REPLACE TEMP VIEW compradores_ti AS SELECT * FROM marts.compradores_ti;

CREATE OR REPLACE TEMP VIEW compradores_categoria_ti AS SELECT * FROM marts.compradores_categoria_ti;

CREATE OR REPLACE TEMP VIEW orden_producto_ti AS SELECT * FROM marts.orden_producto_ti;

CREATE OR REPLACE TEMP VIEW productos_ti AS SELECT * FROM marts.productos_ti;

CREATE OR REPLACE TEMP VIEW ubicacion_compradores_ti AS SELECT * FROM marts.ubicacion_compradores_ti;

CREATE OR REPLACE TEMP VIEW demanda_mensual_ti AS SELECT * FROM marts.demanda_mensual_ti;

CREATE OR REPLACE TEMP VIEW demanda_mensual_compradores_ti AS SELECT * FROM marts.demanda_mensual_compradores_ti;

SELECT * FROM compradores_ti ORDER BY ordenes DESC, organismo;
SELECT * FROM compradores_ti ORDER BY neto_ti_clp DESC NULLS LAST, organismo;
SELECT * FROM compradores_categoria_ti ORDER BY rubro, clase, producto, ordenes DESC, organismo;
SELECT * FROM productos_ti ORDER BY ordenes DESC, producto;
SELECT * FROM productos_ti ORDER BY neto_ti_clp DESC NULLS LAST, producto;
SELECT * FROM ubicacion_compradores_ti ORDER BY organismo, ordenes DESC, region_codigo, comuna, ciudad_sin_comuna;
SELECT region_codigo, region_nombre, count(*) AS ordenes, sum(neto_ti_clp) AS neto_ti_clp
FROM demanda_ti GROUP BY ALL ORDER BY ordenes DESC, region_codigo;
SELECT region_codigo, region_nombre, comuna_codigo, comuna, count(*) AS ordenes, sum(neto_ti_clp) AS neto_ti_clp
FROM demanda_ti GROUP BY ALL ORDER BY ordenes DESC, region_codigo, comuna;
SELECT * FROM demanda_mensual_ti ORDER BY mes;
SELECT * FROM demanda_mensual_compradores_ti ORDER BY mes, organismo, region_codigo, comuna, ciudad_sin_comuna;
