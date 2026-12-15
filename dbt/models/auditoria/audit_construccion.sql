-- Grano: una fila por construcción. Permite saber desde DBeaver qué versión de la base se está consultando.
select
    '{{ run_started_at }}'::timestamptz          as inicio_construccion,
    '{{ invocation_id }}'                         as invocacion_dbt,
    '{{ dbt_version }}'                           as version_dbt,
    (select library_version from pragma_version()) as version_duckdb,
    {{ var('anio') }}                             as anio,
    {{ var('umbral_mediana_n') }}                 as umbral_mediana_n,
    {{ var('tolerancia_sensibilidad_hhi') }}      as tolerancia_sensibilidad_hhi,
    {{ var('umbral_cobertura_advertencia') }}     as umbral_cobertura_advertencia,
    {{ var('min_obs_cola') }}                     as min_obs_cola,
    '{{ var("materializacion_lineas") }}'         as materializacion_lineas
