"""Agregaciones por solicitud. Los enlaces se reducen antes de medir la competencia."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal

from chile_procurement.analysis.accesibilidad.base import END, PRODUCTS, STATES, check
from chile_procurement.analysis.segmentacion.metricas import distribution, ratio


def group(rows, key):
    out = defaultdict(list)
    for row in rows:
        out[row[key]].append(row)
    return out


def hhi(values):
    total = sum(values)
    return float(10000 * sum(x*x for x in values) / (total*total)) if total else None


def outcome(r, match):
    if r["seleccion"] in ("contradictoria", "no verificable", "estado discordante"):
        return r["seleccion"]
    if r["seleccion"] == "coherente":
        return "confirmada con OC" if match else "selección sin confirmar"
    if r["referencias"] or r["estado"] in ("OC Emitida", "Proveedor seleccionado"):
        return "no verificable"
    return {"Cerrada": "pendiente", "Cancelada": "cancelada",
            "Desierta": "desierta"}.get(r["estado"], "no verificable")


def link(t):
    solicitations = {r["solicitud"]: r for r in t["solicitudes"]}
    orders = {r["orden"]: r for r in t["ordenes"]}
    refs = group(t["referencias"], "solicitud")
    uses = Counter(r["orden"] for r in t["referencias"])
    values = {(r["orden"], r["producto"]): r["neto"] for r in t["lineas_agrupadas"]}
    horizon = (END - max(date.fromisoformat(r["cierre"]) for r in solicitations.values())).days
    check(horizon > 0, "Cohorte sin seguimiento")
    for product in t["productos"]:
        p, code = product["producto"], product["solicitud"]
        if p not in PRODUCTS:
            continue
        r = solicitations[code]
        links = []
        for ref in refs[code]:
            order = ref["orden"]
            oc = orders.get(order)
            sent = date.fromisoformat(oc["enviada"]) if oc else None
            lag = (sent-date.fromisoformat(r["cierre"])).days if sent else None
            unit = bool(oc and r["unidad"] and oc["unidad"] == r["unidad"])
            supplier = bool(oc and r["elegida"] and r["elegida"] == oc["proveedor"])
            present = (order, p) in values
            valid = bool(unit and supplier and present and oc["tipo"] == "AG" and lag >= 0)
            strict = valid and r["referencias"] == 1 and uses[order] == 1 and lag <= horizon
            links.append(dict(solicitud=code, producto=p, orden=order, localizada=bool(oc),
                              estado_oc=oc["estado"] if oc else None, misma_unidad=unit,
                              mismo_organismo=oc["organismo"] == r["organismo"] if oc and r["organismo"] else None,
                              mismo_proveedor=supplier, producto_presente=present, dias=lag,
                              coincide=valid, estricta=strict, compartida=uses[order] > 1,
                              envio_2026=bool(sent and sent.year == 2026)))
        t["enlaces"].extend(links)
        confirmed = any(row["estricta"] for row in links)
        active = confirmed and links[0]["estado_oc"] in STATES
        amount = values.get((links[0]["orden"], p)) if active else None
        t["cohortes"].append(dict(solicitud=code, producto=p,
                                  poblacion="unico" if r["codigos"] == 1 else "multiple",
                                  resultado=outcome(r, confirmed), horizonte=horizon,
                                  localizada=any(x["localizada"] for x in links),
                                  confirmada=confirmed, activa=active, neto=amount,
                                  posterior=confirmed and links[0]["envio_2026"]))
    return [{**solicitations[r["solicitud"]], **r} for r in t["cohortes"]]


def summary(rows, actors):
    complete = [r for r in rows if not r["sin_id"] and r["participantes"]]
    n = [r["participantes"] for r in complete]
    weights = Counter(a for r in complete for a in actors[r["solicitud"]])
    check(sum(n) == sum(weights.values()), "Participaciones duplicadas")
    coherent = sum(r["seleccion"] == "coherente" for r in rows)
    matched = sum(r["confirmada"] for r in rows)
    active = sum(r["activa"] for r in rows)
    values = [r["neto"] for r in rows if r["neto"] is not None]
    return dict(solicitudes=len(rows), incompletas=len(rows)-len(complete),
                pares_validos_incluyendo_incompletas=sum(r["participantes"] for r in rows),
                meses=len({r["mes"] for r in rows}), **distribution(n),
                proveedores=len(weights), participaciones=sum(n), uno=n.count(1),
                fraccion_uno=ratio(n.count(1), len(n)), hhi_participacion=hhi(weights.values()),
                seleccion_coherente=coherent, contradictorias=sum(r["seleccion"] == "contradictoria" for r in rows),
                con_referencia=sum(r["referencias"] > 0 for r in rows),
                multiples_oc=sum(r["referencias"] > 1 for r in rows),
                localizadas=sum(r["localizada"] for r in rows), confirmadas=matched,
                confirmacion_sobre_coherentes=ratio(matched, coherent), activas=active,
                actividad_sobre_confirmadas=ratio(active, matched), confirmadas_2026=sum(r["posterior"] for r in rows),
                valorizadas=len(values), neto_vinculado=sum(values, Decimal(0)) if values else None)


def supplier_metrics(t, p, rows, actors):
    history = defaultdict(list)
    selected, money, comparable = Counter(), Counter(), Counter()
    for r in rows:
        if r["sin_id"]:
            continue
        for a in actors[r["solicitud"]]:
            history[a].append(r)
            if r["neto"] is not None:
                comparable[a] += 1
        if r["elegida"]:
            selected[r["elegida"]] += 1
        if r["neto"] is not None:
            money[r["elegida"]] += r["neto"]
    for a, part in sorted(history.items()):
        t["proveedores"].append(dict(producto=p, proveedor=a, participaciones=len(part),
                                     meses=len({r["mes"] for r in part}),
                                     unidades=len({r["unidad"] for r in part if r["unidad"]}),
                                     organismos=len({r["organismo"] for r in part if r["organismo"]}),
                                     selecciones=selected[a], participaciones_comparables=comparable[a],
                                     neto_vinculado=money.get(a)))
    t["comparacion_hhi"].append(dict(producto=p, solicitudes=sum(r["neto"] is not None for r in rows),
                                      participantes=len(comparable), proveedores_oc=len(money),
                                      hhi_participaciones=hhi(comparable.values()), hhi_neto=hhi(money.values())))
    activity = Counter((len(part),len({r["mes"] for r in part})) for part in history.values())
    for (n, months), freq in sorted(activity.items()):
        t["actividad"].append(dict(producto=p, participaciones=n, meses=months, proveedores=freq))
    return set(history)


def analyze(t):
    actors = defaultdict(set)
    for r in t["participaciones"]:
        actors[r["solicitud"]].add(r["proveedor"])
    check(sum(map(len, actors.values())) == len(t["participaciones"]), "Par repetido")
    orders = {r["orden"]: r for r in t["ordenes"]}
    demand = defaultdict(list)
    for r in t["lineas_agrupadas"]:
        oc = orders[r["orden"]]
        if oc["enviada"].startswith("2025") and r["neto"] is not None:
            for dim in ("unidad", "organismo"):
                demand[r["producto"], dim, oc[dim]].append(r["neto"])
    cohorts = group(link(t), "producto")
    sets = []
    for p in PRODUCTS:
        split = group(cohorts[p], "poblacion")
        for pop, rows in [*split.items(), ("total", cohorts[p])]:
            key = dict(producto=p, poblacion=pop)
            total = summary(rows, actors)
            check(total["n"] + total["incompletas"] == len(rows), "Cobertura")
            check(total["valorizadas"] <= total["activas"] <= total["confirmadas"]
                  <= total["seleccion_coherente"] <= len(rows), "Denominadores")
            t["anual"].append(dict(**key, **total))
            for n, freq in sorted(Counter(r["participantes"] for r in rows if not r["sin_id"]).items()):
                t["intensidad"].append(dict(**key, participantes=n, solicitudes=freq))
            for dim in ("mes", "region", "resultado"):
                parts = group(rows, dim)
                for label, part in sorted(parts.items(), key=lambda x: x[0] or ""):
                    t[dim].append({**key, dim: label, **summary(part, actors)})
                check(sum(len(part) for part in parts.values()) == len(rows), "Pérdida en agrupación")
        main = split["unico"]
        sets.append(supplier_metrics(t, p, main, actors))
        for dim in ("unidad", "organismo"):
            for label, part in group(main, dim).items():
                amounts = demand[p, dim, label] if label else []
                t[dim].append({**{"producto": p, dim: label},
                               "nombre": part[0]["institucion" if dim == "organismo" else "nombre_unidad"],
                               "oc_ag_2025": len(amounts), "demanda_ag_2025": sum(amounts) if amounts else None,
                               **summary(part, actors)})
    t["solapamiento"].append(dict(comunes=len(sets[0] & sets[1]), union=len(sets[0] | sets[1])))
