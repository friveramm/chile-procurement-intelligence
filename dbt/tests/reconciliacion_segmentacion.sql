-- Falla si alguna comparación difiere o si cambia el número de comparaciones (1.594).
select resultado, count(*) as comparaciones
from {{ ref('audit_reconciliacion_segmentacion') }}
group by resultado
having resultado = 'DIFERENTE' or (select count(*) from {{ ref('audit_reconciliacion_segmentacion') }}) <> 1594
