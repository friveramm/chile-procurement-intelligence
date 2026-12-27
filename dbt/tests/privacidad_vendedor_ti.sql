-- Nombres publicados: forma societaria reconocible o correspondencia pública documentada, sin RUT ni correo.
select d.proveedor_key
from {{ ref('dim_vendedor_ti') }} d
left join {{ ref('empresas_ti_verificadas') }} v
    on d.nombre_empresa = v.nombre_empresa and d.fuente_vendedor = v.fuente_empresa
where d.nombre_empresa is not null
  and (regexp_matches(d.nombre_empresa, '([0-9]{1,2}\.?[0-9]{3}\.?[0-9]{3}-[0-9Kk]|@)')
       or (not ({{ denominacion_empresa_ti('d.nombre_empresa') }}) and v.nombre_empresa is null))
