"""Diagnóstico local, mayo de 2025. Solo se emiten agregados."""
import csv
import io
import re
import sqlite3
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from statistics import median, quantiles
from zipfile import ZipFile

import pyarrow.parquet as pq

from chile_procurement.analysis.eda_ordenes_de_compra_2025 import SOURCE, STATES, normalize
from chile_procurement.analysis.segmentacion.base import REF, catalog, check, number

PRODUCTS = ("44103103", "90101603")
COT = SOURCE / "cotizaciones_compra_agil/COT_2025-05.zip"
MASTER = REF / "MaestraProd_cm_2239-19-lr23.zip"
FIELDS = """CodigoUnidaddeCompra CodigoCotizacion FechaPublicacionParaCotizar FechaCierreParaCotizar
CodigoProducto Estado RUTProveedor Tamano ProveedorSeleccionado moneda MontoTotal CodigoOC EstadoOC CantidadSolicitada""".split()


def rut(value):
    key = re.sub(r"[.\s-]", "", normalize(value).upper())
    if not re.fullmatch(r"\d+[\dK]", key):
        return ""
    total = sum(int(x)*(2+i % 6) for i, x in enumerate(reversed(key[:-1])))
    return key.lstrip("0") if "0123456789K"[(-total) % 11] == key[-1] and int(key[:-1]) else ""


def read_cot():
    with ZipFile(COT) as archive:
        for member in sorted(archive.namelist()):
            with io.TextIOWrapper(archive.open(member), encoding="latin1", newline="") as stream:
                reader = csv.reader(stream, delimiter=";")
                header = next(reader)
                indices = [header.index(field) for field in FIELDS]
                for row in reader:
                    check(len(row) == len(header) == 30, "Revisar estructura COT")
                    yield tuple(row[i] for i in indices)


def sample():
    ids, all_ids, dates = set(), set(), Counter()
    for _, code, pub, _, product, *_ in read_cot():
        all_ids.add(code)
        dates[pub[:7]] += 1
        if product in PRODUCTS:
            ids.add(code)
    print("Archivo", len(all_ids), dates, "procesos objetivo", len(ids))
    records = defaultdict(list)
    for record in read_cot():
        if record[1] in ids:
            records[record[1]].append(record)
    return records


def orders():
    oc = defaultdict(list)
    fields = "Codigo CodigoUnidadCompra RutSucursal CodigoProveedor FechaEnvio Estado codigoProductoONU".split()
    for month in ("05", "06"):
        t = pq.read_table(SOURCE / f"ordenes_de_compra/2025-{month}.parquet", columns=fields,
                          filters=[("CodigoAbreviadoTipoOC", "=", "AG")])
        for row in zip(*(c.to_pylist() for c in t.columns)):
            oc[row[0]].append(row)
    for rows in oc.values():
        check(len({r[:6] for r in rows}) == 1, "Conflicto de cabecera OC")
    return oc


def describe(records, oc, product):
    count, states, sizes, timing = Counter(), Counter(), Counter(), Counter()
    clean = []
    buyers, bidders, leaders, links = set(), set(), Counter(), Counter()
    competition, days, lags = [], [], []
    supplier_ids = defaultdict(set)
    for code, rows in records.items():
        part = [r for r in rows if r[4] == product]
        if not part:
            continue
        count["filas"] += len(part)
        count["filas_no_con_oc"] += sum(r[8] == "no" and bool(normalize(r[11])) for r in part)
        count["sin_rut"] += sum(not rut(r[6]) for r in part)
        sizes.update((r[7], r[9]) for r in part)
        count["precio_invalido"] += sum((number(r[10]) or 0) <= 0 for r in part)
        check(len({(r[0], r[2], r[3], r[5]) for r in rows}) == 1, "Conflicto solicitud")
        unit, _, pub, close, _, state = rows[0][:6]
        states[state] += 1
        buyers.add(unit)
        days.append((date.fromisoformat(close)-date.fromisoformat(pub)).days)
        products = {r[4] for r in rows}
        offers = defaultdict(set)
        for r in rows:
            key = rut(r[6])
            if key:
                offers[key].add((r[9], r[10], r[8]))
        actors = {rut(r[6]) for r in part} - {""}
        winners = {rut(r[6]) for r in part if r[8] == "si"} - {""}
        ids = {normalize(r[11]) for r in rows} - {""}
        links.update(ids)
        conflict = any(r[8] == "no" and rut(r[6]) in winners for r in part)
        if len(ids) == 1 and len(winners) == 1 and not conflict:
            reference = oc.get(next(iter(ids)))
            if (reference and reference[0][1] == unit and rut(reference[0][2]) in winners
                    and product in {r[-1] for r in reference}):
                count["estricta"] += 1
                count["estricta_un_codigo"] += len(products) == 1
                count["estricta_actividad"] += reference[0][5] in STATES
        count["procesos_enlace"] += any(k in oc for k in ids)
        count["procesos_triple"] += any(k in oc and oc[k][0][1] == unit
                                         and rut(oc[k][0][2]) in winners
                                         and product in {r[-1] for r in oc[k]} for k in ids)
        count["varios_totales"] += any(len({x[1] for x in vals}) > 1 for vals in offers.values())
        count["productos_sin_total_diferenciado"] += len(products) > 1 and all(len(v) == 1 for v in offers.values())
        if len(products) == 1 and len(part) == len(actors) and len(actors) > 1:
            count["comparables_candidatos"] += 1
            amounts = [number(r[10]) for r in part]
            if (len(winners) == 1 and len(ids) == 1 and len({r[13] for r in part}) == 1
                    and (number(part[0][13]) or 0) > 0 and all(r[9] == "CLP" for r in part)
                    and all((a or 0) > 0 for a in amounts)):
                clean.append((max(amounts) - min(amounts))/median(amounts))
        count["si_sin_conflicto"] += bool(winners) and not conflict
        count["cierres_posteriores_mayo"] += close > "2025-05-31"
        count["marcas_ajenas"] += sum(r[8] not in {"si", "no"} for r in part)
        count["varias_oc"] += len(ids) > 1
        count["varios_productos"] += len(products) > 1
        count["mismos_actores"] += actors == set(offers)
        count["multiples_totales_o_marcas"] += any(len(v) > 1 for v in offers.values())
        count["pares_repetidos"] += len(part) > len(actors)
        count["producto_unico_fila_por_actor"] += len(products) == 1 and len(part) == len(actors)
        count["participaciones"] += len(actors)
        count["sin_marca_si"] += not winners
        count["varios_si"] += len(winners) > 1
        count["con_si"] += bool(winners)
        count["con_oc"] += bool(ids)
        count["si_sin_oc"] += bool(winners and not ids)
        count["oc_sin_si"] += bool(ids and not winners)
        count["marca_inconsistente"] += conflict
        count["oferente_unico"] += len(actors) == 1
        bidders.update(actors)
        leaders.update(winners)
        competition.append(len(actors))
        for order in ids:
            if order not in oc:
                continue
            data = oc[order]
            _, buyer, tax, provider, sent, status, _ = data[0]
            count["enlace"] += 1
            count["unidad"] += buyer == unit
            count["rut_si"] += rut(tax) in winners
            count["producto_oc"] += product in {r[-1] for r in data}
            count["actividad"] += status in STATES
            count["triple"] += buyer == unit and rut(tax) in winners and product in {r[-1] for r in data}
            supplier_ids[rut(tax)].add(provider)
            timing[sent[:7]] += 1
            lags.append((date.fromisoformat(sent)-date.fromisoformat(close)).days)
    count.update(unidades=len(buyers), oferentes=len(bidders), seleccionados=len(leaders),
                 seleccion_recurrente=sum(n > 1 for n in leaders.values()), oc_distintas=len(links),
                 oc_repetida=sum(n > 1 for n in links.values()), procesos=len(competition),
                 rut_varios_codigos=sum(len(v) > 1 for v in supplier_ids.values()))
    for label, v in [("oferentes", competition), ("publicación-cierre", days), ("cierre-envío", lags)]:
        if v:
            print(product, label, min(v), median(v), max(v), "negativos", sum(x < 0 for x in v))
    print(product, "comparación preliminar", len(clean),
          float(median(clean)) if clean else None, "intensidad p25/75",
          quantiles(competition, method="inclusive")[::2])
    print(product, states, sizes, timing, dict(count))
    return count


def contrast(records, oc, product, result):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE cot (id, actor, marca, orden, unidad)")
    db.executemany("INSERT INTO cot VALUES (?,?,?,?,?)",
                   ((r[1], rut(r[6]) or None, r[8], normalize(r[11]), r[0])
                    for rows in records.values() for r in rows if r[4] == product))
    db.execute("CREATE TABLE oc (orden, unidad, actor, PRIMARY KEY(orden))")
    db.executemany("INSERT INTO oc VALUES (?,?,?)",
                   ((k, v[0][1], rut(v[0][2])) for k, v in oc.items() if any(r[-1] == product for r in v)))
    stats = db.execute("""
        WITH solicitudes AS (
          SELECT id, count(*) filas, count(DISTINCT actor) n,
                 count(DISTINCT CASE WHEN marca='si' THEN actor END) ganadores
          FROM cot GROUP BY id)
        SELECT sum(filas), count(*), sum(n), sum(n=1), sum(ganadores>0) FROM solicitudes
    """).fetchone()
    keys = "filas procesos participaciones oferente_unico con_si".split()
    check(stats == tuple(result[k] for k in keys), "Diferencia en recuentos SQL")
    linked = db.execute("""SELECT count(DISTINCT orden) FROM cot JOIN oc USING(orden,unidad,actor)
                           WHERE marca='si'""").fetchone()[0]
    check(linked == result["triple"], "Diferencia en enlace SQL")
    strict = db.execute("""
        WITH pairs AS (
          SELECT id, actor, min(marca) lo, max(marca) hi FROM cot GROUP BY id, actor
        ), eligible AS (
          SELECT id FROM pairs GROUP BY id HAVING min(lo=hi)=1 AND sum(hi='si')=1
        ), one_order AS (
          SELECT id FROM cot GROUP BY id HAVING count(DISTINCT nullif(orden,''))=1
        )
        SELECT count(DISTINCT id) FROM cot JOIN eligible USING(id) JOIN one_order USING(id)
        JOIN oc USING(orden,unidad,actor) WHERE marca='si'
    """).fetchone()[0]
    check(strict == result["estricta"], "Diferencia en la muestra estricta")
    db.close()


def other_sources():
    t = pq.read_table(SOURCE / "licitaciones/2025-05.parquet",
                      columns=["CodigoExterno", "CodigoProductoONU", "CodigoProveedor",
                               "Estado Oferta", "Oferta seleccionada", "Codigoitem", "Tipo"])
    print("LIC", len(t), len(t["CodigoExterno"].unique()))
    for product in PRODUCTS:
        rows = [r for r in zip(*(c.to_pylist() for c in t.columns)) if r[1] == product]
        print("LIC", product, len(rows), len({r[0] for r in rows}), Counter((r[3], r[4]) for r in rows),
              "pares", len({(r[0], r[2]) for r in rows}), "tipos", sorted(set(r[6] for r in rows)))
    mapping = catalog(())[0]
    master = defaultdict(set)
    pairs = set()
    with ZipFile(MASTER) as z:
        reader = csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8-sig"))
        for r in reader:
            key = (r["NÚMERO LICITACIÓN"].upper(), r["ID PRODUCTO"])
            master[key].add(r["CÓDIGO ONU"])
            pairs.add((key, rut(r["RUT PROVEEDOR"])))
    t = pq.read_table(SOURCE / "ordenes_de_compra/2025-05.parquet",
                      filters=[("CodigoAbreviadoTipoOC", "=", "CM"), ("codigoProductoONU", "=", "0")],
                      columns=["Codigo_ConvenioMarco", "EspecificacionComprador", "EspecificacionProveedor",
                               "RutSucursal", "IDItem"])
    print("CM", len(t), len(t[0].unique()), "maestra", len(master), "ambiguos", sum(len(v)>1 for v in master.values()))
    counts = Counter()
    for cm, buyer, seller, provider, item in zip(*(c.to_pylist() for c in t.columns)):
        a, b = (re.match(r"^\((\d+)\)", s) for s in (buyer, seller))
        counts["prefijo"] += bool(a)
        counts["ambos"] += bool(a and b and a[1] == b[1])
        if cm == "2239-19-LR23":
            counts["muestra"] += 1
            counts["iditem"] += (cm, item) in master
            if a and b and a[1] == b[1]:
                key = cm, a[1]
                counts["clave"] += key in master
                counts["onu_unico"] += len(master.get(key, set())) == 1 and master[key] <= mapping.keys()
                counts["proveedor"] += bool(rut(provider) and (key, rut(provider)) in pairs)
    print("CM", counts)


if __name__ == "__main__":
    for path in (COT, MASTER):
        print(path.name, sha256(path.read_bytes()).hexdigest())
    other_sources()
    records, oc = sample(), orders()
    for product in PRODUCTS:
        contrast(records, oc, product, describe(records, oc, product))
    print("Controles SQL correctos")
