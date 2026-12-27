{# Identifica familias distintas en líneas de lista cuantificadas. No descompone cantidades ni importes. #}
{% macro familia_lista_ti(texto) %}
    case
        when regexp_matches({{ texto }}, '^(power\s*bank|bateria externa|cargador portatil)\b') then 'Power banks'
        when regexp_matches({{ texto }}, '^microfonos?\b') then 'Micrófonos'
        when regexp_matches({{ texto }}, '^(camaras? web|webcams?)\b') then 'Cámaras web'
        when regexp_matches({{ texto }}, '^(kit|combo|pack|set) (de )?(teclados? (y|[+/]) (mouse|ratones?)|mouse (y|[+/]) teclados?)\b') then 'Kit teclado y mouse'
        when regexp_matches({{ texto }}, '^(teclados?|magic keyboard)\b') then 'Teclados'
        when regexp_matches({{ texto }}, '^(mouse|ratones?|raton)\b') then 'Mouse'
        when regexp_matches({{ texto }}, '^(apple pencil|lapices? digitales?|lapiz digital|stylus)\b') then 'Lápices digitales'
        when regexp_matches({{ texto }}, '^(discos? duros?|discos? externos?|hard drive|ssd)\b') then 'Discos de almacenamiento'
        when regexp_matches({{ texto }}, '^(notebooks?|laptops?|computadores? portatiles?)\b') then 'Portátiles'
        when regexp_matches({{ texto }}, '^(computadores? de escritorio|pc de escritorio|desktop)\b') then 'Computadores de escritorio'
        when regexp_matches({{ texto }}, '^(monitores?|pantallas?)\b') then 'Monitores'
        when regexp_matches({{ texto }}, '^(impresoras?|multifuncionales?)\b') then 'Impresoras'
        when regexp_matches({{ texto }}, '^(escaneres?|escaner|scanners?)\b') then 'Escáneres'
        when regexp_matches({{ texto }}, '^(toner|cartuchos?)\b') then 'Consumibles de impresión'
        when regexp_matches({{ texto }}, '^(pendrives?|memorias? usb)\b') then 'Memorias USB'
        when regexp_matches({{ texto }}, '^(audifonos?|auriculares?|headsets?)\b') then 'Audífonos'
        when regexp_matches({{ texto }}, '^(tablets?|ipad)\b') then 'Tabletas'
        when regexp_matches({{ texto }}, '^(routers?|switches?|switch|access points?)\b') then 'Equipos de red'
        when regexp_matches({{ texto }}, '^(cables? de red|cables? utp|cables? hdmi|cables? usb)\b') then 'Cables'
        when regexp_matches({{ texto }}, '^(servidores?|servidor)\b') then 'Servidores'
        else null
    end
{% endmacro %}

{% macro entradas_lista_ti(texto) %}
    regexp_extract_all({{ texto }}, '(?m)^[ \t]*[-•*][ \t]*[0-9]+[ \t]+([^\r\n]+)', 1)
{% endmacro %}

{% macro familias_lista_ti(texto) %}
    list_sort(list_distinct(list_filter(list_transform({{ entradas_lista_ti(texto) }}, lambda x: {{ familia_lista_ti('x') }}), lambda x: x is not null)))
{% endmacro %}

{% macro kit_teclado_mouse(texto) %}
    regexp_matches({{ texto }}, '\b(kit|combo|set|conjunto|pack) (de )?(teclados?\s*(y|[+/])\s*(mouse|ratones?|raton)|mouse\s*(y|[+/])\s*teclados?)\b')
{% endmacro %}

{% macro listado_revisable(texto) %}
    len({{ entradas_lista_ti(texto) }}) >= 2
      and (len({{ familias_lista_ti(texto) }}) >= 1
           or regexp_matches({{ texto }}, '\b(insumos|productos|items|equipamiento|materiales)\s*,?\s*(segun detalle|a continuacion|detallados|listado)\b'))
{% endmacro %}
