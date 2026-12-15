-- 01 · Explorar el modelo. SQL plano para DBeaver (conexión de solo lectura).

-- ¿Qué versión de la base estoy consultando y con qué umbrales se construyó?
FROM auditoria.audit_construccion;

-- Esquemas, tablas, vistas y filas estimadas. staging son vistas sobre Parquet.
SELECT schema_name AS esquema, table_name AS relacion, 'tabla' AS tipo, estimated_size AS filas
FROM duckdb_tables()
UNION ALL
SELECT schema_name, view_name, 'vista', NULL FROM duckdb_views() WHERE NOT internal
ORDER BY esquema, relacion;

-- Columnas de un hecho con su tipo. DECIMAL(38,13) conserva los montos exactos.
DESCRIBE core.fct_oc_clase;

-- Funciones creadas por la capa analítica (escalares y de tabla).
SELECT function_name, function_type, parameters
FROM duckdb_functions()
WHERE function_name IN ('normalizar', 'codigo', 'decimal_publicado', 'canal_oc', 'metricas_mercado', 'metricas_accesibilidad');
FROM marts.registro_funciones;
