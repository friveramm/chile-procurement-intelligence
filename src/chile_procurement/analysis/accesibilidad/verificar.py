"""Contraste independiente desde los ZIP y OC originales. No se publican claves."""
import csv
import io
import math
import sqlite3
from collections import Counter, defaultdict
from decimal import Decimal, getcontext
from statistics import median
from zipfile import ZipFile

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from chile_procurement.analysis.accesibilidad.base import DEST, PRODUCTS, SOURCE, check
from chile_procurement.ingestion.cotizaciones import sources


def valid(value):
    raw = value.strip().upper().replace(".", "").replace("-", "")
    if len(raw) < 2 or not raw[:-1].isdigit() or not int(raw[:-1]):
        return None
    seq = "234567" * (len(raw)//6+1)
    rest = 11 - sum(int(a)*int(b) for a, b in zip(raw[:-1][::-1], seq)) % 11
    return int(raw[:-1]) if raw[-1] == {11: "0", 10: "K"}.get(rest, str(rest)) else None


def read(name):
    return pq.read_table(DEST / (name+".parquet")).to_pylist()


def zip_check(db):
    db.execute("CREATE TABLE cot(id, prod, actor, flag, mes, estado, oc, unidad, cierre)")
    db.execute("CREATE TABLE mixta(id PRIMARY KEY)")
    audit = {r["mes"]: r for r in read("particiones")}
    for path in sources()[1:]:
        month = path.stem[4:]
        first, mixed, records = {}, set(), []
        count = 0
        with ZipFile(path) as z:
            for f in z.namelist():
                with io.TextIOWrapper(z.open(f), encoding="latin1", newline="") as file:
                    reader = csv.reader(file, delimiter=";")
                    fields = next(reader)
                    i, j, a, s, e, o, u, c = [fields.index(k) for k in (
                        "CodigoCotizacion", "CodigoProducto", "RUTProveedor", "ProveedorSeleccionado",
                        "Estado", "CodigoOC", "CodigoUnidaddeCompra", "FechaCierreParaCotizar")]
                    for row in reader:
                        count += 1
                        code, p = row[i], row[j]
                        if first.setdefault(code, p) != p:
                            mixed.add(code)
                        if p in PRODUCTS:
                            records.append((code, p, valid(row[a]), row[s], month, row[e], row[o], row[u], row[c]))
        check((count, len(first)) == (audit[month]["filas"], audit[month]["solicitudes"]), month)
        db.executemany("INSERT INTO cot VALUES(?,?,?,?,?,?,?,?,?)", records)
        db.executemany("INSERT INTO mixta VALUES(?)", ((code,) for code in mixed))
        print("ZIP", month, count, flush=True)
    db.executescript("""
        CREATE TABLE solicitudes AS
        SELECT id, prod, mes, count(DISTINCT actor) n, count(*)=count(actor) ok,
          count(DISTINCT CASE WHEN flag='si' THEN actor END) ganadores,
          max(CASE WHEN flag='si' THEN actor END) elegido, estado,
          count(DISTINCT CASE WHEN oc NOT IN ('NA','') THEN oc END) n_oc
        FROM cot WHERE id NOT IN (SELECT id FROM mixta) GROUP BY id, prod, mes;
        CREATE TABLE pares AS
        SELECT DISTINCT id, actor FROM cot WHERE id IN (SELECT id FROM solicitudes WHERE ok);
        CREATE INDEX pares_id ON pares(id);
        CREATE TABLE conflictos AS
        SELECT DISTINCT id FROM cot GROUP BY id, actor HAVING min(flag)<>max(flag);
    """)


def verify_metrics(db):
    for row in [*read("anual"), *read("mes")]:
        if row["poblacion"] != "unico":
            continue
        ids = (row["producto"], row.get("mes"))
        where = "prod=? AND mes=coalesce(?,mes)"
        v = db.execute(f"SELECT n,ok FROM solicitudes WHERE {where}", ids).fetchall()
        n = [a for a, good in v if good]
        counts = db.execute(f"""SELECT count(*) FROM pares JOIN solicitudes USING(id)
                                WHERE {where} GROUP BY actor""", ids).fetchall()
        keys = ("solicitudes","n","participaciones","uno","p50","proveedores")
        check((len(v),len(n),sum(n),n.count(1),median(n),len(counts)) == tuple(row[k] for k in keys),
              "Diferencia de intensidad")
        check(math.isclose(sum((100*x/row["participaciones"])**2 for x, in counts), row["hhi_participacion"]),
              "Diferencia en HHI")
        result = db.execute(f"""SELECT count(*) FROM solicitudes WHERE {where} AND ok
          AND ganadores=1 AND estado IN ('OC Emitida','Proveedor seleccionado')
          AND id NOT IN (SELECT id FROM conflictos)""", ids).fetchone()[0]
        check(result == row["seleccion_coherente"], "Diferencia de selección")


def verify_links(db):
    db.executescript("""
        CREATE TABLE ag(oc, unidad, actor, prod, enviada);
        CREATE TABLE candidatas AS
        SELECT DISTINCT id, prod, oc, unidad, cierre, elegido
        FROM solicitudes JOIN cot USING(id,prod,estado)
        WHERE ok AND ganadores=1 AND estado IN ('OC Emitida','Proveedor seleccionado')
        AND n_oc=1 AND oc NOT IN ('NA','') AND id NOT IN (SELECT id FROM conflictos);
        CREATE INDEX id_compra ON candidatas(oc,prod);
    """)
    for cut in read("cortes_oc"):
        path = SOURCE / "ordenes_de_compra" / (cut["mes"]+".parquet")
        t = pq.read_table(path, columns=["Codigo","CodigoUnidadCompra","RutSucursal","codigoProductoONU","FechaEnvio"],
                          filters=[("CodigoAbreviadoTipoOC","=","AG"),("codigoProductoONU","in",PRODUCTS)])
        db.executemany("INSERT INTO ag VALUES (?,?,?,?,?)", (
            (k,u,valid(a),p,d) for k,u,a,p,d in zip(*(c.to_pylist() for c in t.columns))))
    observed = set(db.execute("""
      SELECT DISTINCT id,oc FROM ag JOIN candidatas USING(oc,prod,unidad)
      WHERE actor=elegido AND unidad NOT IN ('NA','')
      AND julianday(enviada)-julianday(cierre) BETWEEN 0 AND
      (SELECT julianday('2026-11-30')-julianday(max(cierre)) FROM cot)
    """))
    primary = {r["solicitud"] for r in read("cohortes") if r["poblacion"]=="unico"}
    expected = {(r["solicitud"],r["orden"]) for r in read("enlaces") if r["estricta"] and r["solicitud"] in primary}
    check(observed == expected, "Enlaces de resultado diferentes")


def verify_money():
    getcontext().prec = 50
    ids = {r["solicitud"]: r for r in read("cohortes") if r["poblacion"] == "unico" and r["confirmada"]}
    orders = {r["orden"]: ids[r["solicitud"]] for r in read("referencias") if r["solicitud"] in ids}
    check(len(orders) == len(ids), "Multiplicación de órdenes")
    wanted = pa.array(list(orders))
    totals = defaultdict(Counter)
    hits = set()
    for month in read("cortes_oc"):
        path = SOURCE / "ordenes_de_compra" / (month["mes"]+".parquet")
        t = pq.read_table(path, columns=["Codigo","codigoProductoONU","totalLineaNeto","RutSucursal","Estado"])
        t = t.filter(pc.is_in(t[0], value_set=wanted))
        by_order = Counter()
        for code, product, amount, supplier, state in zip(*(c.to_pylist() for c in t.columns)):
            r = orders[code]
            if product != r["producto"]:
                continue
            hits.add(code)
            check(r["activa"] == (state in ("Aceptada","Recepcion Conforme")), "Estado posterior")
            if r["neto"] is not None:
                x = Decimal(amount.replace(",", "."))
                by_order[code] += x
                totals[product][valid(supplier)] += x
        for code, x in by_order.items():
            check(x == orders[code]["neto"], "Neto por producto")
    check(hits == set(orders), "OC sin producto")
    for r in read("comparacion_hhi"):
        scores = totals[r["producto"]]
        total = sum(scores.values())
        check(math.isclose(sum((100*float(x/total))**2 for x in scores.values()), r["hhi_neto"]), "HHI neto")
        print(r["producto"], "neto contrastado", total)


if __name__ == "__main__":
    with sqlite3.connect(":memory:") as db:
        db.execute("PRAGMA temp_store=MEMORY")
        zip_check(db)
        verify_metrics(db)
        verify_links(db)
    verify_money()
    print("Verificación independiente correcta")
