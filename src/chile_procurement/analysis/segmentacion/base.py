"""Construcción de la población y controles sobre la orden completa."""
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation, getcontext
from hashlib import sha256
from itertools import groupby
from operator import itemgetter
from typing import NamedTuple
from xml.etree import ElementTree
from zipfile import ZipFile

import pyarrow.compute as pc
import pyarrow.parquet as pq

from chile_procurement.analysis.eda_ordenes_de_compra_2025 import (
    REFERENCES, SOURCE, STATES, cents, normalize, order_month, read_reference,
)

REF = SOURCE / "referencias/2026-12-12"
PILOT = ("44103100", "90101600")
CAT_HASH = "549513de3defc0c67d0643552f33a9d452cf20c24f7bb86b41ca3049ee003c0c"
FIELDS = """Codigo ID FechaEnvio Estado TipoMonedaOC MontoTotalOC_PesosChilenos TotalNetoOC
CodigoOrganismoPublico CodigoProveedor CodigoAbreviadoTipoOC ProcedenciaOC
IDItem codigoProductoONU codigoCategoria monedaItem totalLineaNeto cantidad precioNeto
totalDescuentos totalCargos OrganismoPublico""".split()


class Order(NamedTuple):
    month: int
    buyer: str
    supplier: str
    channel: str
    currency: str
    status: str
    native: Decimal | None
    products: dict
    discrepancies: int
    negative_order: bool

    @property
    def value(self):
        return self.native if self.status == "incluida" else None


def check(test, message):
    if not test:
        raise ValueError(message)


def catalog(classes):
    path = REF / "Listado_rubros_ONU.xlsx"
    check(sha256(path.read_bytes()).hexdigest() == CAT_HASH, "Revisar versión del catálogo")
    mapping, names, paths = {}, {}, defaultdict(set)
    with ZipFile(path) as book:
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml"))
    for row in sheet.iterfind(".//{*}row"):
        kind, first, second, third, cat, label, prod = ("".join(c.itertext()) for c in row)
        if prod == "CodigoProducto":
            continue
        check(prod not in mapping and cat, "Producto duplicado o sin clase")
        mapping[prod], names[prod] = cat, label
        paths[cat].add((kind, first, second, third))
    check(mapping["44103103"] == "44103100", "Revisar clase de tóner")
    for cat in classes:
        check(len(paths[cat]) == 1, f"Jerarquía ausente o ambigua en {cat}")
    return mapping, names, paths


def number(raw):
    try:
        x = Decimal(raw.replace(",", "."))
        return x if x.is_finite() else None
    except (AttributeError, InvalidOperation):
        return None


def channel(kind, origin):
    if kind != "SE":
        return kind
    return {"Proveniente de licitación pública": "SE pública",
            "Proveniente de licitación privada": "SE privada",
            "Proveniente de convenio marco": "SE convenio marco"}.get(origin, "SE otras")


def reason(flag, gross, currency, mixed, nets, head):
    if flag:
        return "listada"
    if cents(gross) is None:
        return "cabecera inválida"
    if mixed:
        return "monedas inconsistentes"
    if currency != "CLP":
        return "otra moneda"
    if None in nets or head is None:
        return "incompleta"
    if abs(sum(nets) - head) > 1:
        return "descuadre"
    if min(nets) < 0:
        return "negativa"
    return "incluida"


def transactions(path):
    raw = pq.read_table(path, columns=FIELDS)
    order = pc.sort_indices(raw["Codigo"])
    for batch in raw.take(order).to_batches(max_chunksize=30000):
        yield from zip(*(c.to_pylist() for c in batch.columns))


def population(classes):
    getcontext().prec = 50
    mapping, names, paths = catalog(classes)
    refs = [read_reference(REF / f, i, c) for f, i, c, _ in REFERENCES]
    seen, segments, controls = set(), defaultdict(list), defaultdict(Counter)
    buyers, negatives = defaultdict(Counter), defaultdict(Counter)
    for month in range(1, 13):
        path = SOURCE / f"ordenes_de_compra/2025-{month:02}.parquet"
        for code, group in groupby(transactions(path), itemgetter(0)):
            lines = list(group)
            header = lines[0][:11]
            _, oid, sent, state, cur, gross, head, buyer, supplier, kind, origin = header
            check(normalize(code) and code not in seen and order_month(sent) == path.stem,
                  "Clave o mes de orden inválido")
            seen.add(code)
            check(all(r[:11] == header for r in lines), "Conflicto en cabecera")
            keys = {normalize(r[11]) for r in lines}
            check("" not in keys and len(keys) == len(lines), "Clave de ítem inválida")
            if state not in STATES:
                continue
            channel_id = channel(kind, origin)
            nets = [number(r[15]) for r in lines]
            mixed = any(r[14] != cur for r in lines)
            flagged = any(oid in ids or code in codes for ids, codes in refs)
            status = reason(flagged, gross, cur, mixed, nets, number(head))
            by_class = defaultdict(list)
            coverage = controls[channel_id]
            coverage["ordenes"] += 1
            coverage["monetarias"] += status == "incluida"
            for r, net in zip(lines, nets):
                cat = mapping.get(r[12])
                check(cat == normalize(r[13]) or (not cat and not normalize(r[13])),
                      "Diferencia entre categoría publicada y catálogo")
                coverage["lineas"] += 1
                coverage["sin_clase"] += cat is None
                if status == "incluida":
                    coverage["neto"] += net
                    if cat is None:
                        coverage["neto_sin_clase"] += net
                if cat in classes:
                    by_class[cat].append((r, net))
                if net is not None and net < 0:
                    bucket = negatives[cur, status]
                    bucket["lineas"] += 1
                    bucket["neto"] += net
                    for field, raw in zip(("cantidad", "precio", "descuento", "cargo"), r[16:20]):
                        x = number(raw)
                        bucket[field] += x is not None and (x < 0 if field in ("precio", "cantidad") else x != 0)
            negative = any(v is not None and v < 0 for v in nets)
            if negative:
                negatives[cur, status]["ordenes"] += 1
            for cat, selected in sorted(by_class.items()):
                products = defaultdict(list)
                discrepancies = 0
                for r, net in selected:
                    products[r[12]].append(net)
                    if status == "incluida":
                        q, p = map(number, r[16:18])
                        discrepancies += q is None or p is None or abs(q*p - net) > 1
                    buyers[normalize(buyer)][normalize(r[20])] += 1
                values = {k: None if None in v or mixed else sum(v) for k, v in products.items()}
                native = None if None in values.values() else sum(values.values())
                segments[cat].append(Order(month, normalize(buyer), normalize(supplier), channel_id,
                                           cur, status, native, values, discrepancies, negative))
        print(path.stem, flush=True)
    return segments, controls, negatives, buyers, mapping, names, paths
