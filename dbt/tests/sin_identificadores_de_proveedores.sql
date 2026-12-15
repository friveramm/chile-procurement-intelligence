-- Privacidad: ninguna tabla o vista del modelo expone código, RUT o nombre de proveedores.
-- Solo se permiten alias HMAC (columnas terminadas en rut_alias o proveedor_key).
-- depends_on: {{ ref('registro_funciones') }}
select table_schema, table_name, column_name
from information_schema.columns
where table_schema in ('staging', 'intermediate', 'core', 'marts', 'auditoria')
  and regexp_matches(lower(column_name),
      '(^|_)(rut|rut_?sucursal|rut_?proveedor|codigo_?proveedor|nombre_?proveedor|razon_?social|sucursal)($|_)')
  and not regexp_matches(lower(column_name), 'rut_alias$')
