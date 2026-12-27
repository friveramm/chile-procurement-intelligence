-- Grano: ítem de OC TI. La naturaleza contractual y el concepto de cobro son atributos distintos.
with textos as (
    select d.* exclude (neto_ti_clp), l.* exclude (orden, producto),
           l.neto_elegible as neto_ti_clp,
           t.nombre_licitacion, t.naturaleza_licitacion, t.evidencia_licitacion,
           h.proveedor_key, v.nombre_empresa, v.fuente_vendedor,
           coalesce(v.nombre_empresa, v.etiqueta, 'Sin proveedor identificado') as vendedor_nombre,
           coalesce(v.evidencia_vendedor, 'Sin proveedor identificado') as evidencia_vendedor,
           lower(strip_accents(coalesce(l.especificacion_comprador, ''))) as comprador,
           lower(strip_accents(coalesce(l.especificacion_proveedor, ''))) as proveedor,
           lower(strip_accents(case when count(*) over (partition by d.orden) = l.lineas_orden
                and count(distinct d.producto) over (partition by d.orden) = 1
                then coalesce(l.nombre_orden, '') else '' end)) as titulo
    from {{ ref('detalle_tipo_ti') }} d
    join {{ ref('lineas_ti') }} l using (orden, producto)
    join {{ ref('fct_oc') }} h on h.orden = d.orden
    left join {{ ref('dim_vendedor_ti') }} v on v.proveedor_key = h.proveedor_key
    left join {{ ref('contexto_licitacion_ti') }} t
        on t.licitacion = l.licitacion and t.organismo = d.organismo
        and t.unidad = d.unidad and t.producto = d.producto
), senales as (
    select *,
           {{ senales_naturaleza('comprador') }} as sc,
           {{ senales_naturaleza('proveedor') }} as sp,
           {{ senales_naturaleza('titulo') }} as st,
           {{ concepto_cobro('comprador') }} as cobro_comprador,
           {{ concepto_cobro('proveedor') }} as cobro_proveedor,
           {{ familias_lista_ti('comprador') }} as familias_comprador,
           {{ familias_lista_ti('proveedor') }} as familias_proveedor,
           {{ kit_teclado_mouse('comprador') }} or {{ kit_teclado_mouse('proveedor') }} as kit_explicito,
           {{ listado_revisable('comprador') }} or {{ listado_revisable('proveedor') }} as listado_revisable
    from textos
), clasificacion as (
    select *,
           {{ categoria_naturaleza('sc') }} as cc,
           {{ categoria_naturaleza('sp') }} as cp,
           {{ categoria_naturaleza('st') }} as ct,
           coalesce(nullif(cobro_comprador, 'Sin evidencia suficiente'), cobro_proveedor) as concepto_cobro
    from senales
), item as (
    select *,
           case
               when cc <> 'Sin evidencia suficiente' and cp <> 'Sin evidencia suficiente' and cc <> cp then 'Mixta o ambigua'
               when cc <> 'Sin evidencia suficiente' then cc
               else cp
           end as naturaleza_item,
           case
               when cc <> 'Sin evidencia suficiente' and cp <> 'Sin evidencia suficiente' then 'Especificaciones de comprador y proveedor'
               when cc <> 'Sin evidencia suficiente' then 'Especificación del comprador'
               when cp <> 'Sin evidencia suficiente' then 'Especificación del proveedor'
               else 'Sin señal explícita'
           end as evidencia_item
    from clasificacion
), contexto as (
    select *,
           case when ct <> 'Sin evidencia suficiente' and naturaleza_licitacion <> 'Sin evidencia suficiente'
                     and ct <> naturaleza_licitacion then 'Mixta o ambigua'
                when naturaleza_licitacion is not null and naturaleza_licitacion <> 'Sin evidencia suficiente' then naturaleza_licitacion
                else ct end as naturaleza_contexto,
           case when naturaleza_licitacion is not null and naturaleza_licitacion <> 'Sin evidencia suficiente' then evidencia_licitacion
                when ct <> 'Sin evidencia suficiente' then 'Título de OC de un producto'
                else 'Sin señal explícita' end as evidencia_contexto
    from item
)
select * exclude (comprador, proveedor, titulo, sc, sp, st, cc, cp, ct, cobro_comprador, cobro_proveedor,
                  naturaleza_item, evidencia_item, naturaleza_contexto, evidencia_contexto, familias_comprador,
                  familias_proveedor, kit_explicito, listado_revisable),
       case when len(familias_comprador) >= 2 or len(familias_proveedor) >= 2 or kit_explicito then 'Compuesto detectado'
            when listado_revisable then 'Listado por revisar'
            else 'Sin señal de composición' end as composicion,
       list_sort(list_distinct(list_concat(familias_comprador, familias_proveedor,
           case when kit_explicito then ['Teclados', 'Mouse'] else []::varchar[] end))) as familias_mencionadas,
       case when len(familias_comprador) >= 2 and len(familias_proveedor) >= 2 then 'Listados cuantificados de comprador y proveedor'
            when len(familias_comprador) >= 2 then 'Listado cuantificado del comprador'
            when len(familias_proveedor) >= 2 then 'Listado cuantificado del proveedor'
            when kit_explicito then 'Kit teclado y mouse explícito'
            when listado_revisable then 'Listado cuantificado de interpretación pendiente'
            else 'Sin señal explícita' end as evidencia_composicion,
       case
           when naturaleza_item = 'Servicios' and naturaleza_contexto = 'Arriendo'
                and concepto_cobro in ('Cargo fijo', 'Cargo variable', 'Copias o impresiones') then 'Arriendo'
           when naturaleza_item <> 'Sin evidencia suficiente' then naturaleza_item
           else naturaleza_contexto
       end as naturaleza,
       case
           when naturaleza_item = 'Servicios' and naturaleza_contexto = 'Arriendo'
                and concepto_cobro in ('Cargo fijo', 'Cargo variable', 'Copias o impresiones') then evidencia_contexto || ' + concepto de cobro'
           when naturaleza_item <> 'Sin evidencia suficiente' then evidencia_item
           else evidencia_contexto
       end as evidencia_naturaleza,
       case when sc.renovacion or sp.renovacion or st.renovacion then 'Renovación explícita' else 'No identificada' end as renovacion
from contexto
