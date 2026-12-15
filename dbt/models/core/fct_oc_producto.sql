-- Grano: OC × producto. Resuelve la relación muchos a muchos entre órdenes y productos.
-- Las claves de la cabecera se heredan para filtrar sin nuevas uniones.
-- neto_monetario es la suma de las líneas del producto cuando la OC completa es monetaria. Si no, es NULL.
-- neto_lineas replica Order.native del piloto: NULL si falta un neto o la OC mezcla monedas.
select
    l.orden,
    l.producto                                                 as producto,
    any_value(coalesce(l.clase, 'SIN_CLASIFICAR'))             as clase,
    any_value(c.periodo_archivo)                               as periodo,
    any_value(c.mes)                                           as mes,
    any_value(c.organismo)                                     as organismo,
    any_value(c.unidad)                                        as unidad,
    any_value(c.region_codigo)                                 as region_codigo,
    any_value(c.canal)                                         as canal,
    any_value(c.proveedor_key)                                 as proveedor_key,
    any_value(c.moneda_oc)                                     as moneda_oc,
    any_value(c.en_actividad)                                  as en_actividad,
    any_value(c.motivo)                                        as motivo,
    any_value(c.en_actividad and c.motivo = 'incluida')        as es_monetaria,
    any_value(c.lineas_negativas) > 0                          as orden_con_negativas,
    count(*)                                                   as lineas,
    case when bool_or(l.neto_linea is null) or any_value(c.monedas_mixtas) then null
         else sum(l.neto_linea) end                            as neto_lineas,
    case when any_value(c.en_actividad and c.motivo = 'incluida') then sum(l.neto_linea) end as neto_monetario,
    -- Diagnóstico cantidad × precio en DOUBLE: el producto de dos DECIMAL(38,13) excede la precisión.
    count(*) filter (where c.motivo = 'incluida' and (
        l.cantidad is null or l.precio is null
        or abs(l.cantidad::double * l.precio::double - l.neto_linea::double) > 1)) as discrepancias_qp
from {{ ref('int_oc__lineas') }} as l
join {{ ref('int_oc__cabeceras') }} as c using (orden)
group by l.orden, l.producto
