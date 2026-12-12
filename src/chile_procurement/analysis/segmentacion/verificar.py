"""Contraste independiente por categoría publicada, con Arrow, decimales y SQLite."""
import sqlite3
from math import isclose
from statistics import median
from collections import defaultdict
from decimal import Decimal as D, getcontext

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from chile_procurement.analysis.eda_ordenes_de_compra_2025 import SOURCE, REFERENCES, STATES, read_reference


def contrast():
    folder = SOURCE.parents[1] / "processed/segmentacion/2025"
    annual = {r["clase"]: r for r in pq.read_table(folder / "segmentos.parquet").to_pylist()}
    classes = list(annual)
    monthly = {(r["clase"], r["mes"]): r for r in pq.read_table(folder / "mensual.parquet").to_pylist()}
    getcontext().prec = 50
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE oc (clase, mes, comprador, proveedor, neto)")
    refs = [read_reference(SOURCE / "referencias/2026-12-12" / f, i, c)
            for f, i, c, _ in REFERENCES]
    cols = """Codigo ID Estado TipoMonedaOC MontoTotalOC_PesosChilenos TotalNetoOC
              totalLineaNeto codigoCategoria CodigoOrganismoPublico CodigoProveedor monedaItem""".split()
    for month in range(1, 13):
        raw = pq.read_table(SOURCE / f"ordenes_de_compra/2025-{month:02}.parquet", columns=cols)
        hits = pc.is_in(raw["codigoCategoria"], value_set=pa.array(classes))
        codes = pc.unique(pc.filter(raw["Codigo"], hits))
        subset = raw.filter(pc.is_in(raw["Codigo"], value_set=codes))
        orders = defaultdict(list)
        for row in zip(*(a.to_pylist() for a in subset.columns)):
            if row[2] in STATES:
                orders[row[0]].append(row)
        for code, lines in orders.items():
            _, oid, _, cur, gross, head, _, _, buyer, supplier, _ = lines[0]
            valid = cur == "CLP" and all(r[10] == cur for r in lines)
            valid &= not any(oid in ids or code in codes for ids, codes in refs)
            try:
                values = [D(r[6].replace(",", ".")) for r in lines]
                valid &= D(gross.replace(",", ".")) > 0 and min(values) >= 0
                valid &= abs(sum(values) - D(head.replace(",", "."))) <= 1
            except (ArithmeticError, AttributeError):
                valid = False
            for cat in {r[7] for r in lines}.intersection(classes):
                net = sum(v for v, r in zip(values, lines) if r[7] == cat) if valid else None
                db.execute("INSERT INTO oc VALUES (?,?,?,?,?)",
                           (cat, month, buyer, supplier, str(net) if valid else None))
    for cat in classes:
        report = annual[cat]
        for month in range(13):
            rows = db.execute("SELECT neto FROM oc WHERE clase=? AND (?=0 OR mes=?)",
                              (cat, month, month)).fetchall()
            amounts = sorted(D(v) for v, in rows if v is not None)
            ref = monthly[cat, month] if month else report
            if (len(rows), len(amounts), sum(amounts)) != (ref["ordenes"], ref["monetarias"], ref["neto"]):
                raise ValueError(f"Discrepancia en {cat}, mes {month}")
            if not month and float(median(amounts)) != report["p50"]:
                raise ValueError("Mediana diferente")
        for actor in ("comprador", "proveedor"):
            observed = db.execute(f"""
              WITH grupos AS (SELECT {actor}, count(*) n, sum(neto) v FROM oc
                              WHERE clase=? GROUP BY {actor})
              SELECT count(*), 10000.0*sum(v*v)/sum(v)/sum(v),
                     10000.0*sum(n*n)/sum(n)/sum(n), max(v)/sum(v) FROM grupos
            """, (cat,)).fetchone()
            keys = ("oc_activos", "clp_hhi", "oc_hhi", "clp_cr1")
            for value, key in zip(observed, keys):
                if not isclose(value, report[actor[:4]+"_"+key], rel_tol=1e-10):
                    raise ValueError(f"Diferencia en {cat} {actor} {key}")
        print(cat, "Actividad, montos, meses, mediana, actores, HHI y CR1 verificados")


if __name__ == "__main__":
    contrast()
