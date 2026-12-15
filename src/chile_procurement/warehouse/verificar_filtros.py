"""Verificación independiente de métricas no aditivas bajo filtros combinados.

Reconstruye las OC desde los Parquet originales con PyArrow y Decimal, sin DuckDB ni SQL, y calcula
las métricas con las funciones del piloto de segmentación (summary, coverage y distribution). Compara
con la función metricas_mercado() de la base publicada en combinaciones de clase, producto, período,
región, organismo, unidad y canal. La región se normaliza con reglas propias, distintas de la seed.
"""
import random
import re
import unicodedata
from collections import Counter, defaultdict
from decimal import Decimal, getcontext
from itertools import groupby
from operator import itemgetter

import duckdb
import pyarrow.compute as pc
import pyarrow.parquet as pq

from chile_procurement.analysis.eda_ordenes_de_compra_2025 import REFERENCES, SOURCE, STATES, normalize, read_reference
from chile_procurement.analysis.segmentacion.base import PILOT, REF, Order, catalog, channel, number, reason
from chile_procurement.analysis.segmentacion.metricas import coverage, distribution, money, summary
from chile_procurement.warehouse.construir import PUBLICADA

CAMPOS = """Codigo ID Estado TipoMonedaOC MontoTotalOC_PesosChilenos TotalNetoOC CodigoOrganismoPublico
CodigoUnidadCompra RegionUnidadCompra CodigoProveedor CodigoAbreviadoTipoOC ProcedenciaOC
codigoProductoONU monedaItem totalLineaNeto cantidad precioNeto""".split()
REGIONES = [("arica", "15"), ("tarapaca", "01"), ("antofagasta", "02"), ("atacama", "03"), ("coquimbo", "04"),
            ("valparaiso", "05"), ("metropolitana", "13"), ("higgins", "06"), ("maule", "07"), ("nuble", "16"),
            ("bio", "08"), ("araucania", "09"), ("rios", "14"), ("lagos", "10"), ("aysen", "11"), ("magallanes", "12")]
METRICAS = ["ordenes", "monetarias", "neto", "cobertura_oc", "prov_oc_activos", "comp_oc_activos", "prov_oc_hhi",
            "prov_clp_hhi", "prov_clp_cr1", "prov_clp_cr5", "prov_clp_cr10", "comp_clp_hhi", "comp_clp_cr1",
            "clp_observables", "clp_observado", "cobertura_neto", "oc_con_negativas", "prov_min_sin_una",
            "prov_max_sin_una", "comp_min_sin_una", "comp_max_sin_una", "n", "media", "desv_pob", "p25", "p50",
            "p75", "p90", "ric"]
EXACTAS = {"ordenes", "monetarias", "neto", "clp_observables", "clp_observado", "oc_con_negativas", "n",
           "prov_oc_activos", "comp_oc_activos"}


def region(etiqueta):
    texto = unicodedata.normalize("NFKD", etiqueta).encode("ascii", "ignore").decode().lower()
    codigos = {c for clave, c in REGIONES if re.search(rf"\b{clave}", texto)}
    if len(codigos) != 1:
        raise ValueError(f"Región no reconocida: {etiqueta!r}")
    return codigos.pop()


def cargar(clases, mes_completo):
    """Una entrada por OC de actividad que toca las clases elegidas o que pertenece a mes_completo."""
    getcontext().prec = 50
    mapping, _, _ = catalog(PILOT)
    listas = [read_reference(REF / f, i, c) for f, i, c, _ in REFERENCES]
    ordenes = []
    for mes in range(1, 13):
        tabla = pq.read_table(SOURCE / f"ordenes_de_compra/2025-{mes:02}.parquet", columns=CAMPOS)
        tabla = tabla.take(pc.sort_indices(tabla["Codigo"]))
        filas = zip(*(c.to_pylist() for c in tabla.columns))
        for codigo, grupo in groupby(filas, itemgetter(0)):
            lineas = list(grupo)
            (_, oid, estado, moneda, bruto, cabecera, organismo, unidad, etiqueta, proveedor, tipo,
             procedencia) = lineas[0][:12]
            if estado not in STATES:
                continue
            clases_oc = {mapping.get(l[12]) for l in lineas}
            if mes != mes_completo and not clases_oc & clases:
                continue
            netos = [number(l[14]) for l in lineas]
            mezcla = any(l[13] != moneda for l in lineas)
            listada = any(oid in ids or codigo in codigos for ids, codigos in listas)
            estado_monetario = reason(listada, bruto, moneda, mezcla, netos, number(cabecera))
            ordenes.append(dict(
                mes=mes, region=region(etiqueta), organismo=normalize(organismo), unidad=normalize(unidad),
                proveedor=normalize(proveedor), canal=channel(tipo, procedencia), moneda=moneda,
                estado=estado_monetario, negativa=any(n is not None and n < 0 for n in netos), mezcla=mezcla,
                lineas=[(l[12], mapping.get(l[12]), n, number(l[15]), number(l[16])) for l, n in zip(lineas, netos)]))
    return ordenes


def orden_piloto(o, seleccion):
    """Construye el Order del piloto con los netos de las líneas seleccionadas (Order.native)."""
    por_producto = defaultdict(list)
    discrepancias = 0
    for producto, _, neto, cantidad, precio in seleccion:
        por_producto[producto].append(neto)
        if o["estado"] == "incluida":
            discrepancias += cantidad is None or precio is None or abs(cantidad * precio - neto) > 1
    valores = {k: None if None in v or o["mezcla"] else sum(v) for k, v in por_producto.items()}
    nativo = None if None in valores.values() else sum(valores.values())
    return Order(o["mes"], o["organismo"], o["proveedor"], o["canal"], o["moneda"], o["estado"], nativo,
                 valores, discrepancias, o["negativa"])


def referencia(ordenes, filtro):
    filas = []
    for o in ordenes:
        if filtro.get("mes_desde") and o["mes"] < filtro["mes_desde"]:
            continue
        if filtro.get("mes_hasta") and o["mes"] > filtro["mes_hasta"]:
            continue
        if any(filtro.get(f"{k}_sel") not in (None, o[k]) for k in ("region", "organismo", "unidad", "canal")):
            continue
        if filtro.get("producto_sel"):
            seleccion = [l for l in o["lineas"] if l[0] == filtro["producto_sel"]]
        elif filtro.get("clase_sel"):
            seleccion = [l for l in o["lineas"] if l[1] == filtro["clase_sel"]]
        else:
            seleccion = o["lineas"]
        if seleccion:
            filas.append(orden_piloto(o, seleccion))
    if not filas:
        return None
    resultado = {**summary(filas), **coverage(filas), **distribution(money(filas))}
    resultado["neto"] = resultado["neto"] if resultado["monetarias"] else None
    return resultado


def comparar(esperado, obtenido):
    diferencias = []
    for m in METRICAS:
        a, b = esperado.get(m), obtenido.get(m)
        if a is None or b is None:
            if not (a is None and b is None):
                diferencias.append((m, a, b))
        elif m in EXACTAS:
            if Decimal(str(a)) != Decimal(str(b)):
                diferencias.append((m, a, b))
        elif abs(float(a) - float(b)) > 1e-9 * max(abs(float(a)), abs(float(b)), 1e-300):
            diferencias.append((m, a, b))
    return diferencias


def casos(con, ordenes, clases):
    """Filtros combinados construidos con valores frecuentes de cada clase muestreada."""
    resultado = []
    for clase in sorted(clases):
        propias = [o for o in ordenes if any(l[1] == clase for l in o["lineas"])]
        frecuente = {k: [v for v, _ in Counter(o[k] for o in propias if o[k]).most_common(2)]
                     for k in ("region", "organismo", "unidad", "canal")}
        producto = Counter(l[0] for o in propias for l in o["lineas"] if l[1] == clase).most_common(1)[0][0]
        base = {"clase_sel": clase}
        resultado += [
            base | {"mes_desde": 1, "mes_hasta": 3, "region_sel": frecuente["region"][0]},
            base | {"canal_sel": frecuente["canal"][0], "region_sel": frecuente["region"][-1]},
            base | {"organismo_sel": frecuente["organismo"][0], "canal_sel": frecuente["canal"][0]},
            base | {"unidad_sel": frecuente["unidad"][0], "mes_desde": 4, "mes_hasta": 9},
            base | {"mes_desde": 6, "mes_hasta": 6, "region_sel": frecuente["region"][-1], "canal_sel": frecuente["canal"][-1]},
            {"producto_sel": producto, "region_sel": frecuente["region"][0], "canal_sel": frecuente["canal"][0]},
            {"producto_sel": producto, "organismo_sel": frecuente["organismo"][0], "mes_desde": 7, "mes_hasta": 12},
        ]
    resultado.append({"mes_desde": 6, "mes_hasta": 6, "region_sel": "13", "canal_sel": "AG"})
    resultado.append({"mes_desde": 6, "mes_hasta": 6, "organismo_sel": Counter(
        o["organismo"] for o in ordenes if o["mes"] == 6).most_common(1)[0][0]})
    return resultado


def main(semilla=20251213):
    con = duckdb.connect(PUBLICADA, read_only=True, config={"memory_limit": "1GB", "threads": 2})
    tamanos = con.execute("""select clase, monetarias from marts.mart_mercado_clase
                             where corte_tipo = 'anual' and clase <> 'SIN_CLASIFICAR'""").fetchall()
    aleatorio = random.Random(semilla)
    estratos = [(30, 100), (100, 1000), (1000, 10000), (10000, 10**9)]
    clases = set(PILOT) | {aleatorio.choice(sorted(c for c, n in tamanos if lo <= n < hi)) for lo, hi in estratos}
    print("Clases muestreadas:", ", ".join(sorted(clases)), flush=True)
    ordenes = cargar(clases, mes_completo=6)
    print(f"OC reconstruidas en Python: {len(ordenes):,}", flush=True)
    total, fallas = 0, 0
    for filtro in casos(con, ordenes, clases):
        argumentos = ", ".join(f"{k} := {v!r}" if isinstance(v, str) else f"{k} := {v}" for k, v in filtro.items())
        cursor = con.execute(f"select * from metricas_mercado({argumentos})")
        nombres = [d[0] for d in cursor.description]
        filas = [dict(zip(nombres, f)) for f in cursor.fetchall()]
        esperado = referencia(ordenes, filtro)
        if esperado is None:
            estado = "sin OC en ambos" if not filas else "DIFERENTE (solo SQL)"
            diferencias = [] if not filas else [("filas", 0, len(filas))]
        else:
            diferencias = comparar(esperado, filas[0]) if filas else [("filas", 1, 0)]
            estado = "coincide" if not diferencias else "DIFERENTE"
        total += 1
        fallas += bool(diferencias)
        ordenes_txt = esperado["ordenes"] if esperado else 0
        print(f"{estado:<10} {ordenes_txt:>7} OC · {argumentos}", flush=True)
        for d in diferencias[:5]:
            print("    ", d)
    print(f"\n{total - fallas}/{total} combinaciones coinciden en {len(METRICAS)} métricas cada una.")
    return int(bool(fallas))


if __name__ == "__main__":
    raise SystemExit(main())
