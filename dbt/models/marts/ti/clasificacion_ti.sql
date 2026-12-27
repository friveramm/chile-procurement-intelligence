WITH sectores AS (
    SELECT organismo, count(DISTINCT sector) AS sectores, min(sector) AS sector
    FROM {{ source('referencias', 'directorio_sectores') }}
    GROUP BY organismo
),
referencia AS (
    SELECT * FROM {{ ref('tipos_institucionales_2025') }}
)
SELECT c.organismo, c.organismo_nombre,
       CASE WHEN s.sectores = 1 THEN s.sector END AS sector_publicado,
       coalesce(r.tipo_institucional, CASE
           WHEN s.sectores IS NULL THEN 'Sin sector en el directorio'
           WHEN s.sectores > 1 THEN 'Sector ambiguo'
           WHEN s.sector = 'MUNICIPALIDADES' THEN 'Sector municipal'
           WHEN s.sector = 'SALUD' THEN 'Sector salud'
           WHEN s.sector = 'FFAA' THEN 'Fuerzas Armadas y policías'
           WHEN s.sector = 'OBRAS PÚBLICAS' THEN 'Sector obras públicas'
           WHEN s.sector = 'LEGISLATIVO Y JUDICIAL' THEN 'Sector legislativo y judicial'
           WHEN s.sector = 'GOB. CENTRAL, UNIVERSIDADES' THEN 'Servicios y otros del Gobierno Central'
           WHEN s.sector = 'OTROS' THEN 'Otros del directorio'
           ELSE s.sector
       END) AS tipo_institucional,
       CASE
           WHEN r.organismo IS NOT NULL THEN 'Identificación por código y fuente'
           WHEN s.sectores = 1 THEN 'Sector del directorio'
           ELSE 'Clasificación pendiente'
       END AS evidencia_tipo,
       CASE WHEN r.organismo IS NOT NULL THEN '2025' ELSE 'Directorio de diciembre de 2026' END AS vigencia_tipo,
       coalesce(r.fuente_tipo, 'https://transparenciachc.blob.core.windows.net/oc-da/Instituciones_compradoras.zip') AS fuente_tipo
FROM {{ ref('compradores_ti') }} AS c
LEFT JOIN sectores AS s USING (organismo)
LEFT JOIN referencia AS r USING (organismo)
