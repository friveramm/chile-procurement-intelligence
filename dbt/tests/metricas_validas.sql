-- Ningún mart expone indicadores matemáticamente inválidos.
{%- set modelos = ['mart_mercado_clase', 'mart_mercado_producto'] %}
{%- for m in modelos %}
{%- for lado in ['prov', 'comp'] %}
{%- for b in ['oc', 'clp'] %}
select '{{ m }}' as modelo, '{{ lado }}_{{ b }}' as indicador, count(*) as filas_invalidas
from {{ ref(m) }}
where ({{ lado }}_{{ b }}_hhi is not null and (
          {{ lado }}_{{ b }}_hhi > 10000 * (1 + 1e-12)
       or {{ lado }}_{{ b }}_hhi < 10000.0 / {{ lado }}_{{ b }}_activos_positivos * (1 - 1e-9)
       or {{ lado }}_{{ b }}_sin_id <> 0))
   or ({{ lado }}_{{ b }}_cr5 is not null and {{ lado }}_{{ b }}_activos < 5)
   or ({{ lado }}_{{ b }}_cr10 is not null and {{ lado }}_{{ b }}_activos < 10)
   or {{ lado }}_{{ b }}_cr1 > coalesce({{ lado }}_{{ b }}_cr5, 1) + 1e-12
   or {{ lado }}_{{ b }}_cr5 > coalesce({{ lado }}_{{ b }}_cr10, 1) + 1e-12
   or {{ lado }}_{{ b }}_cr10 > 1 + 1e-12
having count(*) > 0
union all
{%- endfor %}
{%- endfor %}
select '{{ m }}', 'distribucion', count(*)
from {{ ref(m) }}
where (n = 0 and (p50 is not null or media is not null))
   or (cobertura_neto is not null and (cobertura_neto < 0 or clp_observado <= 0))
   or (mediana_publicable and n < {{ var('umbral_mediana_n') }})
having count(*) > 0
{{ 'union all' if not loop.last }}
{%- endfor %}
