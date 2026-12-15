-- La función metricas_mercado() con un solo filtro debe reproducir la fila precalculada del mart.
-- depends_on: {{ ref('registro_funciones') }}
{%- set columnas = ['ordenes', 'monetarias', 'neto', 'compradores_activos', 'proveedores_activos', 'p50',
                    'prov_clp_hhi', 'comp_clp_hhi', 'prov_oc_cr5', 'prov_min_sin_una', 'cobertura_neto'] %}
{%- set casos = [
    ("clase_sel := '44103100'", "clase = '44103100' and corte_tipo = 'anual'", 'mart_mercado_clase'),
    ("clase_sel := '90101600', mes_desde := 3, mes_hasta := 3", "clase = '90101600' and corte = '2025-03'", 'mart_mercado_clase'),
    ("clase_sel := '90101600', region_sel := '05'", "clase = '90101600' and corte_tipo = 'region' and corte = '05'", 'mart_mercado_clase'),
    ("clase_sel := '44103100', canal_sel := 'AG'", "clase = '44103100' and corte_tipo = 'canal' and corte = 'AG'", 'mart_mercado_clase'),
    ("producto_sel := '44103103'", "producto = '44103103' and corte_tipo = 'anual'", 'mart_mercado_producto')
] %}
{%- for filtro, condicion, mart in casos %}
select '{{ filtro | replace("'", "''") }}' as caso, count(*) as diferencias
from metricas_mercado({{ filtro }}) as f, {{ ref(mart) }} as m
where {{ condicion }}
  and ({% for c in columnas %}{{ ' or ' if not loop.first }}not (f.{{ c }} is not distinct from m.{{ c }}
        or abs(f.{{ c }}::double - m.{{ c }}::double) <= 1e-9 * abs(m.{{ c }}::double)){% endfor %})
having count(*) > 0
{{ 'union all' if not loop.last }}
{%- endfor %}
