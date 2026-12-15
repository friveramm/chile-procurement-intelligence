select * from {{ ref('audit_reconciliacion_accesibilidad') }} where resultado = 'DIFERENTE'
