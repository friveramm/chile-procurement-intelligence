"""Estadística descriptiva sobre una fila por orden y clase."""
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import groupby
from math import isclose
from statistics import pstdev

from chile_procurement.analysis.segmentacion.base import check

ZERO = Decimal(0)


def groups(rows, key):
    result = defaultdict(list)
    for row in rows:
        result[getattr(row, key)].append(row)
    return result


def money(rows):
    return [r.value for r in rows if r.value is not None]


def ratio(a, b):
    return float(a / b) if b else None


def distribution(values):
    v = sorted(values)
    n = len(v)
    result = {"n": n, "media": ratio(sum(v), n), "desv_pob": pstdev(map(float, v)) if n else None}
    for p in (0, 10, 25, 50, 75, 90, 95, 99, 100):
        i, fraction = divmod((n - 1) * p, 100)
        result[f"p{p}"] = float(v[i] + (v[min(i+1, n-1)] - v[i])*fraction/100) if n else None
    result["ric"] = result["p75"] - result["p25"] if n else None
    return result


def concentration(rows, actor, weighted):
    scores = Counter()
    for r in rows:
        if not weighted or r.value is not None:
            scores[getattr(r, actor)] += r.value if weighted else 1
    total = sum(scores.values())
    missing = scores.pop("", 0)
    valid = total > 0 and not missing
    shares = sorted((ratio(x, total) for x in scores.values()), reverse=True) if valid else []
    check(not valid or isclose(sum(shares), 1), "Cuotas sin cierre")
    return {"activos": len(scores), "sin_id": missing,
            "hhi": 10000 * sum(s*s for s in shares) if valid else None,
            **{f"cr{k}": sum(shares[:k]) if len(shares) >= k else None for k in (1, 5, 10)}}


def influence(rows, actor):
    """Rango exacto del HHI al omitir cada orden monetaria por turno."""
    totals = Counter()
    for r in rows:
        if r.value is not None:
            totals[getattr(r, actor)] += r.value
    total = sum(totals.values())
    squares = sum(x*x for x in totals.values())
    if totals[""] or any(r.value == total for r in rows):
        return None, None
    values = []
    for r in rows:
        x = r.value
        if x is not None:
            adjusted = squares - 2*x*totals[getattr(r, actor)] + x*x
            values.append(float(10000*adjusted/(total-x)**2))
    return min(values, default=None), max(values, default=None)


def summary(rows):
    v = money(rows)
    result = dict(ordenes=len(rows), monetarias=len(v), neto=sum(v, ZERO),
                  cobertura_oc=ratio(len(v), len(rows)))
    for actor, name in [("supplier", "prov"), ("buyer", "comp")]:
        for weighted, basis in [(False, "oc"), (True, "clp")]:
            for key, x in concentration(rows, actor, weighted).items():
                result[f"{name}_{basis}_{key}"] = x
    return result


def coverage(rows):
    observable = [r.native for r in rows if r.currency == "CLP" and r.native is not None]
    base = sum(observable, ZERO)
    result = dict(clp_observables=len(observable), clp_observado=base,
                  cobertura_neto=ratio(sum(money(rows)), base) if all(x >= 0 for x in observable) else None,
                  oc_con_negativas=sum(r.negative_order for r in rows))
    for actor, prefix in [("supplier", "prov"), ("buyer", "comp")]:
        low, high = influence(rows, actor)
        result[prefix+"_min_sin_una"], result[prefix+"_max_sin_una"] = low, high
    return result


def continuity(rows):
    months = sorted({r.month for r in rows})
    runs = groupby(enumerate(months), lambda t: t[1]-t[0])
    return len(months), max((len(list(g)) for _, g in runs), default=0)


def entities(rows, actor, labels, aliases):
    total = sum(money(rows), ZERO)
    result = []
    for key, part in groups(rows, actor).items():
        v = money(part)
        months, run = continuity(part)
        value = sum(v, ZERO)
        data = dict(ordenes=len(part), monetarias=len(v), neto=value if v else None,
                    cuota_clp=ratio(value, total) if v else None, cuota_oc=len(part)/len(rows),
                    meses=months, racha=run, meses_clp=continuity([r for r in part if r.value is not None])[0],
                    oc_mes_activo=len(part)/months)
        if actor == "buyer":
            partners = groups(part, "supplier")
            data.update(comprador=key or None, organismo=labels[key].most_common(1)[0][0] or None,
                        proveedores=len(set(partners)-{""}), **distribution(v))
            data["cuota_lider_oc"] = concentration(part, "supplier", False)["cr1"]
            top = concentration(part, "supplier", True)["cr1"]
            data["cuota_lider_clp"] = top
            if top is not None:
                leader = min(partners, key=lambda k: (-sum(money(partners[k])), k))
                rel = partners[leader]
                data.update(lider=aliases.get(leader), oc_lider=len(rel), meses_lider=continuity(rel)[0])
        else:
            data.update(proveedor=aliases.get(key), compradores=len(set(groups(part, "buyer"))-{""}))
        result.append(data)
    result.sort(key=lambda x: -(x["neto"] if x["neto"] is not None else -1))
    cumulative = ZERO
    for row in result:
        if row["neto"] is not None:
            cumulative += row["neto"]
        row["acumulada_clp"] = ratio(cumulative, total) if row["neto"] is not None else None
    check(cumulative == total and sum(d["ordenes"] for d in result) == len(rows), "Entidades")
    return result


def analyze(rows, labels, mapping, names, cat):
    check(rows, f"Sin actividad en {cat}")
    tables = defaultdict(list)
    overall = summary(rows)
    tables["segmentos"].append(dict(**overall, **coverage(rows), **distribution(money(rows)),
                                    discrepancias_qp=sum(r.discrepancies for r in rows)))
    for field, table, label in [("month", "mensual", "mes"), ("channel", "mecanismos", "canal")]:
        parts = groups(rows, field)
        for k in (range(1, 13) if field == "month" else sorted(parts)):
            tables[table].append({label: k, **summary(parts[k]), **coverage(parts[k])})
        for key in ("ordenes", "monetarias", "neto"):
            check(sum(x[key] for x in tables[table]) == overall[key], table)
    aliases = {key: f"P{i:05}" for i, key in enumerate(sorted(set(groups(rows, "supplier"))-{""}), 1)}
    for actor, table in [("buyer", "compradores"), ("supplier", "proveedores")]:
        tables[table] = entities(rows, actor, labels, aliases)
        if actor == "buyer":
            totals = [r["neto"] for r in tables[table] if r["comprador"] and r["neto"] is not None]
            tables["distribucion_compradores"].append(distribution(totals))
        for row in tables[table]:
            row.update({f"mes_{i:02}": 0 for i in range(1, 13)})
        index = {r["comprador" if actor == "buyer" else "proveedor"]: r for r in tables[table]}
        for r in rows:
            key = (r.buyer or None) if actor == "buyer" else aliases.get(r.supplier)
            index[key][f"mes_{r.month:02}"] += 1
    counts = Counter((d["ordenes"], d["meses"], d["racha"]) for d in tables["proveedores"] if d["proveedor"])
    for (n, months, run), freq in sorted(counts.items()):
        tables["actividad_proveedores"].append(dict(ordenes=n, meses=months, racha=run, proveedores=freq))
    for buyer, part in groups(rows, "buyer").items():
        for ch, subset in groups(part, "channel").items():
            tables["comprador_canal"].append(dict(comprador=buyer, canal=ch, ordenes=len(subset),
                                                   monetarias=len(money(subset)), neto=sum(money(subset), ZERO)))
    cuts = defaultdict(list)
    products = defaultdict(list)
    for r in rows:
        cuts[r.channel, r.currency, r.status].append(r)
        for p in r.products:
            products[p].append(r)
    for (ch, cur, reason), part in sorted(cuts.items()):
        native = [r.native for r in part if r.native is not None]
        tables["cobertura"].append(dict(canal=ch, moneda=cur, motivo=reason, ordenes=len(part),
                                        observables=len(native), neto_nativo=sum(native) if native else None))
    for p in sorted(k for k, v in mapping.items() if v == cat):
        part = [r._replace(native=r.products[p]) for r in products[p]]
        tables["productos"].append(dict(producto=p, nombre=names[p], **summary(part)))
    check(sum(d["neto"] for d in tables["productos"]) == overall["neto"], "Suma por producto")
    eligible = sorted((r for r in rows if r.value is not None), key=lambda r: -r.value)
    for scenario, part in [("base", eligible), ("sin mayor", eligible[1:]),
                           ("sin cinco mayores", eligible[5:]),
                           ("sin discrepancias qp", [r for r in eligible if not r.discrepancies])]:
        tables["sensibilidad"].append(dict(escenario=scenario, **summary(part), **distribution(money(part))))
    return tables
