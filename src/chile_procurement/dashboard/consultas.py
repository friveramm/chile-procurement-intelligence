"""Consultas de demanda TI sobre el detalle publicado por dbt."""
from pathlib import Path

import duckdb

BASE = Path(__file__).resolve().parents[3] / "data/warehouse/chile_procurement.duckdb"
DETALLE = "marts.detalle_lineas_ti"
FILTROS = {
    "tipo": "tipo_institucional", "rubro": "rubro", "producto": "producto",
    "region": "region_codigo", "comuna": "comuna_codigo", "mes": "month(fecha_envio)",
    "organismo": "organismo", "unidad": "unidad", "orden": "orden",
    "naturaleza": "naturaleza", "renovacion": "renovacion", "cobro": "concepto_cobro",
    "composicion": "composicion", "vendedor": "proveedor_key",
}
NIVELES = {
    "tipo": ("tipo_institucional", "tipo_institucional"),
    "organismo": ("organismo", "organismo_nombre"),
    "unidad": ("unidad", "unidad_nombre"),
    "orden": ("orden", "orden"),
    "producto": ("producto", "producto_nombre"),
    "region": ("region_codigo", "region_nombre"),
    "comuna": ("comuna_codigo", "comuna"),
    "evidencia": ("evidencia_tipo", "evidencia_tipo"),
    "naturaleza": ("naturaleza", "naturaleza"),
    "renovacion": ("renovacion", "renovacion"),
    "cobro": ("concepto_cobro", "concepto_cobro"),
    "composicion": ("composicion", "composicion"),
    "vendedor": ("proveedor_key", "vendedor_nombre"),
}
METRICAS = """
    count(distinct orden) AS ordenes,
    count(distinct organismo) AS entidades,
    count(distinct producto) AS productos,
    count(*) AS items,
    count(*) FILTER (WHERE composicion = 'Compuesto detectado') AS items_compuestos,
    sum(neto_ti_clp) FILTER (WHERE composicion = 'Compuesto detectado') AS neto_compuesto,
    count(*) FILTER (WHERE composicion = 'Listado por revisar') AS items_revision,
    sum(neto_ti_clp) FILTER (WHERE composicion = 'Listado por revisar') AS neto_revision,
    count(distinct orden) FILTER (WHERE neto_ti_clp IS NOT NULL) AS ordenes_con_neto,
    count(distinct orden) FILTER (WHERE comuna_codigo IS NOT NULL) AS ordenes_con_comuna,
    sum(neto_ti_clp) AS neto
"""


def conectar():
    return duckdb.connect(str(BASE), read_only=True, config={"threads": 2, "memory_limit": "1GB"})


def filas(conexion, sql, valores=()):
    resultado = conexion.execute(sql, valores)
    columnas = [col[0] for col in resultado.description]
    return [dict(zip(columnas, fila)) for fila in resultado.fetchall()]


def seleccion(filtros):
    condiciones, valores = [], []
    for clave, columna in FILTROS.items():
        if valor := filtros.get(clave):
            if valor == "__sin_dato__" and clave in ("comuna", "region", "unidad", "vendedor"):
                condiciones.append(f"{columna} IS NULL")
            else:
                if clave == "mes":
                    valor = int(valor)
                    if not 1 <= valor <= 12:
                        raise ValueError("Mes fuera del intervalo")
                condiciones.append(f"{columna} = ?")
                valores.append(valor)
    return " WHERE " + " AND ".join(condiciones) if condiciones else "", valores


def opciones(conexion):
    campos = {**NIVELES, "rubro": ("rubro", "rubro")}
    resultado = {}
    for clave in ("tipo", "rubro", "producto", "region", "comuna", "naturaleza", "renovacion", "cobro", "composicion", "vendedor"):
        codigo, nombre = campos[clave]
        region = ", region_codigo AS region" if clave == "comuna" else ""
        resultado[clave] = filas(conexion, f"""
            SELECT DISTINCT {codigo} AS codigo, {nombre} AS nombre {region}
            FROM {DETALLE} ORDER BY nombre NULLS LAST, codigo
        """)
    return resultado


def grupo(conexion, nivel, donde, valores, limite=None, pagina=0, metrica="ordenes"):
    codigo, nombre = NIVELES[nivel]
    orden = "neto DESC NULLS LAST" if metrica == "neto" else "ordenes DESC"
    paginacion = " LIMIT ? OFFSET ?" if limite else ""
    parametros = [*valores, limite, pagina * limite] if limite else valores
    evidencia = ", min(evidencia_vendedor) AS evidencia_vendedor, min(fuente_vendedor) AS fuente_vendedor" if nivel == "vendedor" else ""
    return filas(conexion, f"""
        SELECT {codigo} AS codigo, min({nombre}) AS nombre, {METRICAS}{evidencia}
        FROM {DETALLE}{donde} GROUP BY {codigo}
        ORDER BY {orden}, codigo NULLS LAST{paginacion}
    """, parametros)



def detalle_lineas(conexion, filtros, donde, valores, pagina, metrica):
    """Pagina los ítems del corte y busca solo dentro de sus especificaciones publicadas."""
    origen = DETALLE
    parametros = list(valores)
    if busqueda := filtros.get("busqueda", "").strip():
        donde += " AND " if donde else " WHERE "
        donde += """(
            contains(lower(strip_accents(coalesce(especificacion_comprador, ''))), lower(strip_accents(?)))
            OR contains(lower(strip_accents(coalesce(especificacion_proveedor, ''))), lower(strip_accents(?)))
        )"""
        parametros.extend((busqueda, busqueda))
    cantidad = conexion.execute(f"SELECT count(*) FROM {origen}{donde}", parametros).fetchone()[0]
    orden = "neto_elegible DESC NULLS LAST, " if metrica == "neto" else ""
    registros = filas(conexion, f"""
        SELECT orden, producto, producto_nombre, item, fecha_envio, organismo_nombre,
               unidad_nombre, especificacion_comprador, especificacion_proveedor,
               cantidad, unidad_medida, moneda, precio_unitario, neto_publicado, neto_elegible,
               naturaleza, evidencia_naturaleza, renovacion, nombre_orden,
               concepto_cobro, licitacion, nombre_licitacion,
               composicion, familias_mencionadas, evidencia_composicion,
               proveedor_key, vendedor_nombre, evidencia_vendedor, fuente_vendedor
        FROM {origen}{donde}
        ORDER BY {orden}fecha_envio DESC, orden, producto, item
        LIMIT 50 OFFSET ?
    """, [*parametros, pagina * 50])
    return registros, cantidad


def consultar(conexion, filtros):
    donde, valores = seleccion(filtros)
    nivel = filtros.get("nivel", "tipo")
    if nivel not in NIVELES and nivel != "linea":
        raise ValueError("Nivel desconocido")
    pagina = max(0, int(filtros.get("pagina", "0")))
    metrica = filtros.get("metrica", "ordenes")
    total = filas(conexion, f"SELECT {METRICAS} FROM {DETALLE}{donde}", valores)[0]
    mensual = filas(conexion, f"""
        SELECT m.mes, coalesce(a.ordenes, 0) AS ordenes,
               coalesce(a.entidades, 0) AS entidades, a.neto,
               coalesce(a.ordenes_con_neto, 0) AS ordenes_con_neto,
               coalesce(a.ordenes_con_comuna, 0) AS ordenes_con_comuna
        FROM range(1, 13) AS m(mes)
        LEFT JOIN (SELECT month(fecha_envio) AS mes, {METRICAS}
                   FROM {DETALLE}{donde} GROUP BY mes) a USING (mes)
        ORDER BY m.mes
    """, valores)
    mensual_tipo = filas(conexion, f"""
        WITH actividad AS (
            SELECT tipo_institucional, month(fecha_envio) AS mes, {METRICAS}
            FROM {DETALLE}{donde} GROUP BY tipo_institucional, mes
        ), tipos AS (SELECT DISTINCT tipo_institucional FROM actividad)
        SELECT t.tipo_institucional, m.mes, coalesce(a.ordenes, 0) AS ordenes,
               coalesce(a.entidades, 0) AS entidades, a.neto,
               coalesce(a.ordenes_con_neto, 0) AS ordenes_con_neto,
               coalesce(a.ordenes_con_comuna, 0) AS ordenes_con_comuna
        FROM tipos t CROSS JOIN range(1, 13) m(mes)
        LEFT JOIN actividad a USING (tipo_institucional, mes)
        ORDER BY t.tipo_institucional, m.mes
    """, valores)
    if nivel == "linea":
        detalle, cantidad = detalle_lineas(conexion, filtros, donde, valores, pagina, metrica)
    else:
        codigo = NIVELES[nivel][0]
        cantidad = conexion.execute(f"SELECT count(*) FROM (SELECT {codigo} FROM {DETALLE}{donde} GROUP BY {codigo})", valores).fetchone()[0]
        detalle = grupo(conexion, nivel, donde, valores, 50, pagina, metrica)
    resultado = {
        "total": total, "mensual": mensual, "mensual_tipo": mensual_tipo,
        "tipos": grupo(conexion, "tipo", donde, valores, 8, metrica=metrica),
        "productos": grupo(conexion, "producto", donde, valores, 8, metrica=metrica),
        "territorio": grupo(conexion, "region", donde, valores, metrica=metrica),
        "evidencia": grupo(conexion, "evidencia", donde, valores),
        "naturalezas": grupo(conexion, "naturaleza", donde, valores, metrica=metrica),
        "renovaciones": grupo(conexion, "renovacion", donde, valores),
        "composiciones": grupo(conexion, "composicion", donde, valores, metrica=metrica),
        "vendedores": grupo(conexion, "vendedor", donde, valores, 10, metrica=metrica),
        "detalle": detalle,
        "cantidad": cantidad, "pagina": pagina,
    }
    if filtros.get("organismo"):
        resultado["clasificacion"] = filas(conexion, """
            SELECT organismo, organismo_nombre, tipo_institucional, sector_publicado,
                   evidencia_tipo, vigencia_tipo, fuente_tipo
            FROM marts.clasificacion_ti WHERE organismo = ?
        """, [filtros["organismo"]])
    if filtros.get("orden"):
        resultado["lineas"] = filas(conexion, f"""
            SELECT orden, fecha_envio, producto, producto_nombre, rubro, clase,
                   organismo_nombre, unidad_nombre, region_nombre, comuna, evidencia_comuna,
                   evidencia_tipo, canal, sum(neto_ti_clp) AS neto
            FROM {DETALLE}{donde} GROUP BY ALL ORDER BY producto
        """, valores)
    return resultado
