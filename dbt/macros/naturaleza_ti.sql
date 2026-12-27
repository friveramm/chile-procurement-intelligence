{# Señales explícitas, aplicadas por separado a cada fuente de texto. Las categorías son inferencias revisables. #}
{% macro senales_naturaleza(texto) %}
    struct_pack(
        compra := regexp_matches({{ texto }}, '\b(compra|adquisicion|compraventa|venta) (directa )?(de|del|para adquirir) (los |las |un |una |[0-9]+ )?(equipos?|equipamiento|insumos|materiales?|suministros|impresoras?|multifuncionales?|computadores?|computadoras?|notebooks?|laptops?|portatiles?|servidores?|hardware|monitores?|pantallas?|discos?|accesorios?|repuestos?|cables?|routers?|switches?|perifericos?|tablets?|teclados?|mouse|ratones|scanner|escaneres|toner|cartuchos?|proyectores?|baterias?|componentes?|memorias?|computacion)\b'),
        arriendo := regexp_matches({{ texto }}, '(^|[.;:\n]|\b(servicio(s)?( integral(es)?)?( de)?|contratacion (de|del)|solicitud (de|del)|contrato( (de|del))?|renovacion( (de|del))?|suministro( (de|del))?|por concepto de|costo fijo (de|por)|pago (de|por)|cuota (de|por))\s+)\s*(arriendo|arrendamiento|leasing|alquiler)\b')
            or regexp_matches({{ texto }}, '\b(arriendo|arrendamiento|leasing|alquiler) (mensual|anual|(de )?([0-9]+ )?(impresoras?|equipos?|computadores?|notebooks?|vehiculos?|servidores?|licencias?|multifuncionales?|hardware|impresion))\b'),
        servicio := regexp_matches({{ texto }}, '\b(servicio(s)?( integral(es)?)?( de)?|contratacion (de|del)|solicitud (de|del)|contrato( (de|del))? servicio(s)?( de)?)\s*(impresion|impresoras?|fotocopiado|copiado|digitalizacion|soporte|mantencion|mantenimiento|reparacion|instalacion|implementacion|integracion|consultoria|desarrollo|configuracion|capacitacion|hosting|alojamiento|internet|conectividad|monitoreo|seguridad|ciberseguridad|procesamiento|almacenamiento|telecomunicaciones|respaldo|mesa de ayuda|operacion|administracion|gestion)\b')
            or regexp_matches({{ texto }}, '\b(impresion administrada|gestion de impresion|outsourcing de impresion|costo (fijo|variable) (de |por )?(copias?|impresiones?)|valor (por )?copias?|cobro por (copia|impresion))\b'),
        licencia := regexp_matches({{ texto }}, '(^|[.;:\n]|\b(compra|adquisicion|renovacion|contratacion|suministro|provision|activacion) (de |del |las |los )?)\s*(licencias?|licenciamiento|suscripcion(es)?)\b')
            or regexp_matches({{ texto }}, '\b(licencia(s)? (anual(es)?|mensual(es)?|perpetua(s)?|de software|microsoft|office|adobe|antivirus)|suscripcion(es)? (anual(es)?|mensual(es)?|de software)|software as a service|saas)\b'),
        negacion := regexp_matches({{ texto }}, '\b(sin|no incluye|no considera|no corresponde a|no es)\s+(el |la |un |una |servicio de )?(arriendo|arrendamiento|leasing|alquiler|compra|adquisicion|licencia(s)?|licenciamiento|suscripcion(es)?|servicio(s)?)\b'),
        renovacion := regexp_matches({{ texto }}, '\b(renovacion|prorroga|extension) (de |del |de la |de los |de las )?(contratos?|servicios?|licencias?|suscripciones?|arriendo|arrendamiento|mantenimiento|soporte|suministro arriendo)\b')
    )
{% endmacro %}

{% macro categoria_naturaleza(senales) %}
    case
        when {{ senales }}.negacion and ({{ senales }}.compra or {{ senales }}.arriendo or {{ senales }}.servicio or {{ senales }}.licencia) then 'Mixta o ambigua'
        when ({{ senales }}.compra::int + {{ senales }}.arriendo::int + {{ senales }}.servicio::int + {{ senales }}.licencia::int) > 1 then 'Mixta o ambigua'
        when {{ senales }}.arriendo then 'Arriendo'
        when {{ senales }}.servicio then 'Servicios'
        when {{ senales }}.licencia then 'Licencia o suscripción'
        when {{ senales }}.compra then 'Compra de bienes'
        else 'Sin evidencia suficiente'
    end
{% endmacro %}

{% macro concepto_cobro(texto) %}
    case
        when regexp_matches({{ texto }}, '\b(costo|cargo|valor|cobro) fijo\b')
             and regexp_matches({{ texto }}, '\b(costo|cargo|valor|cobro) variable\b|\bfijo y variable\b') then 'Mixto o ambiguo'
        when regexp_matches({{ texto }}, '\b(costo|cargo|valor|cobro) fijo\b') then 'Cargo fijo'
        when regexp_matches({{ texto }}, '\b(costo|cargo|valor|cobro) variable\b') then 'Cargo variable'
        when regexp_matches({{ texto }}, '^\s*(copias?|impresiones?)(\s+(color|blanco|negro|b/n|mono|mensual|segun|correspondientes))?\s*([.:;,]|$)')
             or regexp_matches({{ texto }}, '\b(valor|cobro|precio) (por )?(copia|impresion)\b') then 'Copias o impresiones'
        else 'Sin evidencia suficiente'
    end
{% endmacro %}
