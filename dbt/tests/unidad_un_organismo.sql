-- En las OC del año, cada unidad de compra pertenece a un único organismo (jerarquía válida).
select codigo(unidad_txt) as unidad, count(distinct codigo(organismo_txt)) as organismos
from {{ ref('int_oc__lineas') }}
where codigo(unidad_txt) is not null
group by 1
having count(distinct codigo(organismo_txt)) > 1
