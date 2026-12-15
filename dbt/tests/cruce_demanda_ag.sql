select * from {{ ref('audit_cruce_demanda_ag') }} where resultado = 'DIFERENTE'
