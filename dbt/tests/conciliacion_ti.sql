-- La clasificación y el territorio conservan el grano, las órdenes y los montos del estudio.
with ordenes as (
    select count(*) as filas, count(distinct orden) as ordenes,
           count(distinct organismo) as organismos, count(neto_ti_clp) as monetarias,
           count(comuna_codigo) as comunas, sum(neto_ti_clp) as neto
    from {{ ref('demanda_ti') }}
), detalle as (
    select count(*) as filas, count(distinct (orden, producto)) as pares,
           count(distinct orden) as ordenes, count(distinct organismo) as organismos,
           count(distinct orden) filter (where neto_ti_clp is not null) as monetarias,
           count(distinct orden) filter (where comuna_codigo is not null) as comunas,
           sum(neto_ti_clp) as neto
    from {{ ref('detalle_tipo_ti') }}
)
select * from ordenes a cross join detalle b
where a.filas <> a.ordenes or b.filas <> b.pares
   or a.ordenes <> b.ordenes or a.organismos <> b.organismos
   or a.monetarias <> b.monetarias or a.comunas <> b.comunas
   or a.neto is distinct from b.neto
