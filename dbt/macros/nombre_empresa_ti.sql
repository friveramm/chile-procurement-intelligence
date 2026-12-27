{# Denominaciones empresariales publicadas con forma societaria reconocible. No incluye RUT ni nombres personales sin evidencia. #}
{% macro denominacion_empresa_ti(nombre) %}
    regexp_matches(lower(strip_accents(trim({{ nombre }}))), '\b(spa|s\.?\s*a\.?|s\.?\s*r\.?\s*l\.?|ltda\.?|limitada|e\.?\s*i\.?\s*r\.?\s*l\.?|sociedad anonima|sociedad por acciones)\s*$')
    and not regexp_matches({{ nombre }}, '([0-9]{1,2}\.?[0-9]{3}\.?[0-9]{3}-[0-9Kk]|@)')
{% endmacro %}
