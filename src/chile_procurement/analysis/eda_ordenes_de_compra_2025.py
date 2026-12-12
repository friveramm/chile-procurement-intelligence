"""EDA reproducible de órdenes de Mercado Público enviadas en 2025."""
import argparse
import csv
import hashlib
import heapq
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from functools import lru_cache
from itertools import islice
from pathlib import Path

import pyarrow.parquet as pq

SOURCE = Path(__file__).resolve().parents[3] / "data/raw/chilecompra"
STATES = {"Aceptada", "Recepcion Conforme"}
MISSING = {"", "NA", "N/A", "NULL", "0", "-1", "NAN"}
CORPORATE = re.compile(r"(?<!\w)(?:SPA|LTDA\.?|LIMITADA|S\.?\s*A\.?|EIRL)(?!\w)$", re.I)
COLUMNS = (
    "Codigo", "ID", "FechaEnvio", "Estado", "MontoTotalOC_PesosChilenos", "TipoMonedaOC",
    "CodigoProveedor", "CodigoOrganismoPublico", "NombreProveedor", "OrganismoPublico",
    "IDItem", "RubroN1", "codigoProductoONU", "NombreroductoGenerico",
)
REFERENCES = (
    ("hist_OC_erroneas.csv", "idoc", "numoc", "órdenes con errores"),
    ("hist_moneda_H_vs_I.csv", "porID", "porCode", "diferencias de moneda"),
)


@dataclass
class Results:
    rows: int = 0
    issues: Counter = field(default_factory=Counter)
    states: Counter = field(default_factory=Counter)
    month_orders: Counter = field(default_factory=Counter)
    month_value: Counter = field(default_factory=Counter)
    month_with_value: Counter = field(default_factory=Counter)
    suppliers: Counter = field(default_factory=Counter)
    supplier_value: Counter = field(default_factory=Counter)
    buyers: Counter = field(default_factory=Counter)
    buyer_value: Counter = field(default_factory=Counter)
    rubrics: Counter = field(default_factory=Counter)
    products: Counter = field(default_factory=Counter)
    product_buyers: dict = field(default_factory=lambda: defaultdict(Counter))
    product_names: dict = field(default_factory=lambda: defaultdict(Counter))
    buyer_names: dict = field(default_factory=lambda: defaultdict(Counter))
    supplier_names: dict = field(default_factory=lambda: defaultdict(Counter))
    snapshots: list = field(default_factory=list)
    exclusions: Counter = field(default_factory=Counter)
    top_amounts: list = field(default_factory=list)


def normalize(value):
    text = " ".join((value or "").split())
    return "" if text.upper() in MISSING else text


def read_reference(path, id_field, code_field):
    ids, codes = set(), set()
    with path.open(encoding="iso-8859-1", newline="") as handle:
        rows = csv.DictReader(handle, delimiter=";")
        if not {id_field, code_field}.issubset(rows.fieldnames or []):
            raise ValueError(f"Cabecera inesperada en {path.name}")
        for row in rows:
            if key := normalize(row[id_field]):
                ids.add(key)
            if key := normalize(row[code_field]):
                codes.add(key)
    return ids, codes


@lru_cache(maxsize=370)
def order_month(value):
    return date.fromisoformat(value).strftime("%Y-%m")


@lru_cache(maxsize=65536)
def cents(value):
    try:
        amount = Decimal((value or "").strip().replace(",", "."))
        if not amount.is_finite() or amount <= 0:
            return None
        return int((amount * 100).to_integral_value(rounding=ROUND_HALF_UP))
    except InvalidOperation:
        return None


def inspect_partition(path, result):
    headers = {}
    rubrics = defaultdict(set)
    products = defaultdict(set)
    line_keys = set()
    month = path.stem
    with pq.ParquetFile(path) as parquet:
        result.snapshots.append((month, parquet.schema_arrow.metadata[b"source_etag"].decode()))
        for batch in parquet.iter_batches(batch_size=40_000, columns=list(COLUMNS)):
            result.rows += batch.num_rows
            for row in zip(*(batch.column(column).to_pylist() for column in COLUMNS)):
                code, order_id, sent, state, amount, currency, supplier, buyer = row[:8]
                supplier_name, buyer_name, item, rubric, product, product_name = row[8:]
                if not normalize(code) or order_month(sent) != month:
                    raise ValueError(f"{month}: falta el código de orden o la fecha no coincide con el archivo")
                header = (order_id, state, amount, currency, normalize(supplier), normalize(buyer))
                if headers.setdefault(code, header) != header:
                    raise ValueError(f"{month}: cabeceras contradictorias para una misma orden")
                line_key = (code, item)
                if not normalize(item) or line_key in line_keys:
                    raise ValueError(f"{month}: clave de línea faltante o duplicada")
                line_keys.add(line_key)

                if state not in STATES:
                    continue
                result.issues["líneas de la población"] += 1
                if buyer_name := normalize(buyer_name):
                    result.buyer_names[header[-1]][buyer_name] += 1
                if supplier_name := normalize(supplier_name):
                    result.supplier_names[header[-2]][supplier_name] += 1
                if rubric := normalize(rubric):
                    rubrics[code].add(rubric)
                else:
                    result.issues["líneas sin rubro"] += 1
                if product and re.fullmatch(r"[0-9]{8}", product) and product != "00000000":
                    products[code].add(product)
                    if product_name := normalize(product_name):
                        result.product_names[product][product_name] += 1
                else:
                    result.issues["líneas sin producto"] += 1
    return headers, rubrics, products


def summarize(source, refs_dir):
    paths = [source / "ordenes_de_compra" / f"2025-{month:02d}.parquet" for month in range(1, 13)]
    if missing := [path.name for path in paths if not path.is_file()]:
        raise FileNotFoundError(f"Faltan particiones: {', '.join(missing)}")
    references = []
    reference_hashes = []
    for name, id_field, code_field, label in REFERENCES:
        path = refs_dir / name
        ids, codes = read_reference(path, id_field, code_field)
        references.append((label, ids, codes))
        reference_hashes.append((name, hashlib.sha256(path.read_bytes()).hexdigest()))

    result = Results()
    seen = set()
    for path in paths:
        month = path.stem
        headers, rubrics, products = inspect_partition(path, result)
        if not seen.isdisjoint(headers):
            raise ValueError(f"{month}: hay órdenes repetidas entre particiones")
        seen.update(headers)
        for code, (order_id, state, amount, currency, supplier, buyer) in headers.items():
            result.states[state] += 1
            if state not in STATES:
                continue
            result.month_orders[month] += 1
            result.suppliers[supplier] += 1
            result.buyers[buyer] += 1
            result.rubrics.update(rubrics.get(code, ()))
            classified = products.get(code, ())
            result.products.update(classified)
            result.issues["órdenes sin producto"] += not classified
            for product in classified:
                if buyer:
                    result.product_buyers[product][buyer] += 1

            flagged = False
            for label, ids, codes in references:
                by_id, by_code = order_id in ids, code in codes
                if by_id or by_code:
                    flagged = True
                    result.issues[label] += 1
                    result.issues[f"{label}: coincidencia por una sola clave"] += by_id != by_code
            value = cents(amount)
            if flagged:
                result.exclusions["listadas"] += 1
            elif value is None:
                result.exclusions["monto no positivo o inválido"] += 1
            else:
                result.month_with_value[month] += 1
                result.month_value[month] += value
                result.supplier_value[supplier] += value
                result.buyer_value[buyer] += value
                result.issues["valor en moneda de origen distinta de CLP"] += currency != "CLP"
                if len(result.top_amounts) < 5:
                    heapq.heappush(result.top_amounts, value)
                else:
                    heapq.heappushpop(result.top_amounts, value)

    count = sum(result.month_orders.values())
    value = sum(result.month_value.values())
    if not (count == sum(result.buyers.values()) == sum(result.suppliers.values())
            == sum(result.month_with_value.values()) + sum(result.exclusions.values())
            and value == sum(result.buyer_value.values()) == sum(result.supplier_value.values())):
        raise ValueError("Los totales mensuales, de compradores y de proveedores no concilian")
    return result, reference_hashes


def digits(number, places=0):
    return f"{number:,.{places}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def billions(amount):
    return digits(Decimal(amount) / 100_000_000_000, 2)


def pct(numerator, denominator):
    return f"{digits(100 * Decimal(numerator) / denominator, 1)} %" if denominator else "—"


def name_of(names, key, fallback):
    if not names.get(key):
        return fallback
    return min(names[key], key=lambda label: (-names[key][label], label))


def ranked(counter, top):
    return sorted((key for key in counter if key), key=lambda key: (-counter[key], key))[:top]


def table(columns, rows):
    def cell(value):
        return str(value).replace("|", "\\|")

    return "\n".join([
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
        *("| " + " | ".join(map(cell, row)) + " |" for row in rows),
    ])


def render(r, reference_hashes):
    orders = sum(r.month_orders.values())
    value = sum(r.month_value.values())
    with_value = sum(r.month_with_value.values())
    observed = sum(r.states.values())
    high_count = max(r.month_orders, key=r.month_orders.get)
    low_count = min(r.month_orders, key=r.month_orders.get)
    high_value = max(r.month_value, key=r.month_value.get)
    products = ranked(r.products, 10)

    def buyer_name(code):
        return name_of(r.buyer_names, code, "Sin nombre publicado")

    def product_name(code):
        return name_of(r.product_names, code, "Sin nombre publicado")

    def money_ranking(values, counts, label):
        return ((label(code), digits(counts[code]), billions(values[code])) for code in ranked(values, 10))

    def named_suppliers():
        for position, code in enumerate(ranked(r.supplier_value, len(r.supplier_value)), 1):
            names = r.supplier_names.get(code, {})
            corporate_names = {name: count for name, count in names.items() if CORPORATE.search(name)}
            if corporate_names:
                label = min(corporate_names, key=lambda name: (-corporate_names[name], name))
                yield position, label, digits(r.suppliers[code]), billions(r.supplier_value[code])

    headings = ("Entidad", "Órdenes", "Mil millones CLP")
    rubrics = table(("Rubro publicado", "Órdenes", "% de la población"),
                    ((key, digits(r.rubrics[key]), pct(r.rubrics[key], orders)) for key in ranked(r.rubrics, 8)))
    product_table = table(("Código ONU", "Producto o servicio", "Órdenes"),
                          ((code, product_name(code), digits(r.products[code])) for code in products))
    buyer_products = table(
        ("Código ONU", "Producto o servicio", "Código organismo", "Organismo", "Órdenes del producto"),
        ((code, product_name(code), buyer, buyer_name(buyer), digits(r.product_buyers[code][buyer]))
         for code in products for buyer in ranked(r.product_buyers[code], 2)),
    )
    publicly_named = list(islice(named_suppliers(), 10))
    suppliers = table(("Puesto general", "Proveedor publicado", "Órdenes", "Mil millones CLP"), publicly_named)
    unnamed_in_top = 10 - sum(position <= 10 for position, *_ in publicly_named)
    buyers = table(headings, money_ranking(r.buyer_value, r.buyers,
                                          lambda code: f"{buyer_name(code)} ({code})"))
    states = table(("Estado publicado", "Órdenes", "Población principal"),
                   ((state, digits(count), "Sí" if state in STATES else "No")
                    for state, count in r.states.most_common()))
    months = table(("Mes de envío", "Órdenes", "Órdenes con monto utilizable", "Mil millones CLP"),
                   ((month, digits(count), digits(r.month_with_value[month]), billions(r.month_value[month]))
                    for month, count in sorted(r.month_orders.items())))
    snapshots = table(("Partición de órdenes", "ETag del ZIP de origen"), r.snapshots)
    hashes = table(("Referencia local", "SHA-256 del CSV"), reference_hashes)
    return f"""# EDA de órdenes de compra de Mercado Público, 2025

Se observaron **{digits(orders)} órdenes aceptadas o con recepción conforme** enviadas en 2025. Sus montos utilizables sumaron **{billions(value)} mil millones de CLP nominales**. El análisis describe órdenes publicadas en Mercado Público. Los pagos efectivos, la ejecución presupuestaria y las compras fuera de la plataforma quedan fuera de su cobertura.

## 1. ¿Cuánto compra el Estado?

Las 12 particiones contienen {digits(r.rows)} filas y {digits(observed)} órdenes distintas de todos los estados publicados. La población principal representa el {pct(orders, observed)} de las órdenes observadas. De ella, {digits(with_value)} órdenes aportan al monto y {digits(orders - with_value)} quedan fuera de esa suma. Se agrega una vez el monto de cabecera de cada orden elegible.

{states}

## 2. ¿Qué productos y servicios compra?

Se mide la frecuencia de órdenes distintas con al menos una línea del rubro o producto. Una orden puede aparecer en varios rubros o productos. Los conteos de estas tablas no son aditivos.

{rubrics}

{product_table}

Hay {digits(r.issues['líneas sin producto'])} de {digits(r.issues['líneas de la población'])} líneas ({pct(r.issues['líneas sin producto'], r.issues['líneas de la población'])}) sin un código ONU utilizable. {digits(r.issues['órdenes sin producto'])} órdenes ({pct(r.issues['órdenes sin producto'], orders)}) carecen por completo de un producto clasificado. No se asigna el valor de cabecera a cada producto o rubro.

## 3. ¿A quiénes les compra?

Se observan {digits(sum(bool(code) for code in r.suppliers))} códigos de proveedor distintos. Órdenes sin código de proveedor utilizable: {digits(r.suppliers.get("", 0))}. La tabla muestra los diez proveedores de mayor monto con una denominación societaria reconocible en la fuente. «Puesto general» indica su posición entre todos los proveedores ordenados por monto. {unnamed_in_top} de los diez primeros puestos no cumplen el criterio de publicación del nombre. Sus importes sí forman parte del total. La agrupación por código no consolida grupos empresariales.

{suppliers}

## 4. ¿Qué organismos compran esos productos?

Se observan {digits(sum(bool(code) for code in r.buyers))} códigos de organismo comprador. La primera tabla ordena organismos por monto de órdenes. La segunda muestra los dos compradores con más órdenes para cada producto frecuente, una señal para investigar posibles clientes.

{buyers}

{buyer_products}

## 5. ¿Cómo evoluciona a través del tiempo?

El mayor número de órdenes fue en {high_count} ({digits(r.month_orders[high_count])}) y el menor en {low_count} ({digits(r.month_orders[low_count])}). El mayor monto se observó en {high_value} ({billions(r.month_value[high_value])} mil millones CLP). Un año permite describir el comportamiento mensual. Para estimar crecimiento interanual o estacionalidad hacen falta períodos comparables.

{months}

## Metodología y controles

- **Población.** Órdenes enviadas en 2025 con estado observado en el extracto «Aceptada» o «Recepcion Conforme». El estado puede haberse actualizado después del envío. Los demás estados se muestran en el inventario de cobertura.
- **Granularidad.** Se verificó la fecha de envío contra la partición, la unicidad del código de orden entre meses y del par orden–ítem a nivel línea, y la consistencia de los campos de cabecera usados. Para compradores y proveedores se agrupa por código. Se muestra la etiqueta publicada más frecuente por línea. En proveedores se elige entre las etiquetas que terminan en un sufijo societario reconocible.
- **Monto.** Se usa el campo publicado MontoTotalOC_PesosChilenos. Se interpreta coma decimal y notación científica con aritmética decimal y se redondea por orden a dos decimales. {digits(r.issues['valor en moneda de origen distinta de CLP'])} órdenes valorizadas tienen una moneda o unidad de origen distinta de CLP. Se usa la conversión del publicador, sin recalcular tipos de cambio.
- **Exclusiones monetarias.** Se cotejan ID y código con las listas de ChileCompra del 12 de diciembre de 2026. Coinciden {digits(r.issues['órdenes con errores'])} órdenes con la primera lista y {digits(r.issues['diferencias de moneda'])} con la segunda. La coincidencia por una sola de las claves afecta a {digits(r.issues['órdenes con errores: coincidencia por una sola clave'])} y {digits(r.issues['diferencias de moneda: coincidencia por una sola clave'])} órdenes, respectivamente. La unión excluye {digits(r.exclusions['listadas'])} órdenes del monto. Exclusiones adicionales por monto no positivo o no interpretable: {digits(r.exclusions['monto no positivo o inválido'])}. Los conteos de actividad las conservan.
- **Sensibilidad.** Las cinco órdenes de mayor monto utilizable representan el {pct(sum(r.top_amounts), value)} del total. No se aplicó un recorte adicional por importe. El total responde a los criterios de este EDA y puede diferir del publicado por ChileCompra.
- **Reconciliación.** Los totales mensuales concilian con los agrupados por comprador y por proveedor. Los importes de las tablas se muestran redondeados a dos decimales en miles de millones de CLP, por lo que sumarlos puede introducir diferencias de redondeo.

Fuentes: [descargas masivas de órdenes](https://datos-abiertos.chilecompra.cl/descargas/ordenes-y-licitaciones), [listas complementarias](https://datos-abiertos.chilecompra.cl/descargas/complementos), [cifras oficiales de referencia](https://www.chilecompra.cl/estadisticas-mercado-publico/) e [inventario local](data_sources.md).

### Reproducción

Desde la raíz del repositorio, con los Parquet y las referencias locales:

~~~bash
.venv/bin/python -m chile_procurement.analysis.eda_ordenes_de_compra_2025
~~~

{snapshots}

{hashes}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fuente", type=Path, default=SOURCE)
    parser.add_argument("--referencias", type=Path)
    args = parser.parse_args()
    references = args.referencias or (args.fuente / "referencias/2026-12-12")
    print(render(*summarize(args.fuente, references)), end="")


if __name__ == "__main__":
    main()
