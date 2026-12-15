-- Grano: mes calendario del año analizado. Cumple dos roles: mes de envío de OC y mes de publicación de cotizaciones.
select
    strftime(d, '%Y-%m')               as periodo,
    year(d)                            as anio,
    month(d)                           as mes,
    quarter(d)                         as trimestre,
    d                                  as primer_dia
from (select unnest(generate_series(make_date({{ var('anio') }}, 1, 1), make_date({{ var('anio') }}, 12, 1), interval 1 month))::date as d)
