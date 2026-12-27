SELECT d.orden, d.fecha_envio, d.organismo, d.organismo_nombre, d.unidad, u.nombre AS unidad_nombre,
       c.tipo_institucional, c.evidencia_tipo, c.sector_publicado, c.vigencia_tipo, c.fuente_tipo,
       d.region_codigo, d.region_nombre, d.comuna_codigo, d.comuna, d.evidencia_comuna, d.canal,
       p.rubro, p.clase, p.producto, p.producto_nombre, p.neto_ti_clp
FROM {{ ref('orden_producto_ti') }} AS p
JOIN {{ ref('demanda_ti') }} AS d USING (orden)
JOIN {{ ref('clasificacion_ti') }} AS c ON c.organismo = d.organismo
LEFT JOIN {{ ref('dim_unidad_compra') }} AS u ON u.unidad = d.unidad AND u.organismo = d.organismo
