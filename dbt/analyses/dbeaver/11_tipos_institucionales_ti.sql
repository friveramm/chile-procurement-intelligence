-- Consultas sobre los modelos TI publicados por dbt.
CREATE OR REPLACE TEMP VIEW clasificacion_ti AS SELECT * FROM marts.clasificacion_ti;

CREATE OR REPLACE TEMP VIEW detalle_tipo_ti AS SELECT * FROM marts.detalle_tipo_ti;

CREATE OR REPLACE TEMP VIEW resumen_tipo_ti AS SELECT * FROM marts.resumen_tipo_ti;

CREATE OR REPLACE TEMP VIEW mensual_tipo_ti AS SELECT * FROM marts.mensual_tipo_ti;

CREATE OR REPLACE TEMP VIEW territorial_tipo_ti AS SELECT * FROM marts.territorial_tipo_ti;

CREATE OR REPLACE TEMP VIEW productos_tipo_ti AS SELECT * FROM marts.productos_tipo_ti;
