"""Relaciones del piloto. Se conservan los identificadores personales solo en memoria."""
import csv
import hmac
import io
import json
import os
import secrets
from collections import Counter, defaultdict
from datetime import date
from decimal import getcontext
from zipfile import ZipFile

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from chile_procurement.analysis.diagnostico_accesibilidad import PRODUCTS, rut
from chile_procurement.analysis.eda_ordenes_de_compra_2025 import REFERENCES, SOURCE, STATES, normalize, read_reference
from chile_procurement.analysis.segmentacion.base import REF, check, number, reason
from chile_procurement.ingestion.cotizaciones import DIRECTORY, digest, sources

DEST = SOURCE.parents[1] / "processed/accesibilidad/2025"
END = date(2026, 11, 30)
COLUMNS = """CodigoCotizacion CodigoProducto FechaPublicacionParaCotizar FechaCierreParaCotizar
CodigoUnidaddeCompra Estado RUTProveedor ProveedorSeleccionado CodigoOC EstadoOC Tamano""".split()


def secret():
    path = SOURCE.parents[1] / "private/accesibilidad.key"
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not path.exists():
        check(not (DEST / "participaciones.parquet").exists(), "Restaurar la clave del corte anterior")
        with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0), 0o600), "wb") as stream:
            stream.write(secrets.token_bytes(32))
    key = path.read_bytes()
    # Windows no representa los permisos POSIX; el acceso depende de las ACL de la carpeta.
    private = os.name == "nt" or not path.stat().st_mode & 0o077
    check(len(key) == 32 and private, "Revisar permisos de la clave")
    return key


def alias(key, raw):
    code = rut(raw)
    return hmac.digest(key, code.encode(), "sha256").hex() if code else None


def directory():
    result = {}
    with ZipFile(DIRECTORY) as z:
        with io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream, delimiter=";"):
                unit = normalize(row["Código Unidad de Compra"])
                check(unit and unit not in result, "Unidad ausente o repetida en directorio")
                result[unit] = (normalize(row["Codigo Institución"]), row["Institución"],
                                row["Unidad de Compra"], normalize(row["Región Unidad de Compra"]))
    return result


def selection(actors, incomplete):
    winners = [actor for actor, flags in actors.items() if "si" in flags]
    if any({"si", "no"} <= flags for flags in actors.values()) or len(winners) > 1:
        return "contradictoria", None
    if incomplete or any(flags - {"si", "no"} for flags in actors.values()):
        return "no verificable", None
    return ("coherente", winners[0]) if winners else ("sin positiva", None)


def requests(key, tables):
    def metadata(path):
        info = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        check(info["sha256"] == digest(path), "Verificar el ZIP de origen")
        tables["fuentes"].append(dict(archivo=path.name, **info))
        return info
    metadata(DIRECTORY)
    units = directory()
    seen, audits = {}, tables["particiones"]
    for path in sources()[1:]:
        period = path.stem[4:]
        parquet = path.with_suffix(".parquet")
        t = pq.read_table(parquet, columns=COLUMNS[:3]+["Estado"])
        meta = t.schema.metadata
        check(meta[b"sha256"].decode() == metadata(path)["sha256"], "Versión de COT diferente")
        grouped = t.group_by(["CodigoCotizacion", "Estado"]).aggregate([])
        count = pc.count_distinct(t[0]).as_py()
        check(count == len(grouped), "Estado contradictorio dentro de una partición")
        for code, state in zip(*(a.to_pylist() for a in grouped.columns)):
            check(normalize(code), "Solicitud sin clave")
            if code in seen:
                raise ValueError("Solicitud en dos particiones, cambio de estado: " + str(state != seen[code]))
            seen[code] = state
        dates = pc.unique(t[2]).to_pylist()
        check(all(date.fromisoformat(d).strftime("%Y-%m") == period for d in dates), "Fecha fuera de mes")
        targets = pc.unique(pc.filter(t[0], pc.is_in(t[1], value_set=pa.array(PRODUCTS))))
        audits.append(dict(mes=period, filas=len(t), solicitudes=count, objetivo=len(targets),
                           primera=min(dates), ultima=max(dates), dias_observados=len(dates),
                           version=int(meta[b"version"]), sha256=meta[b"sha256"].decode(),
                           archivo_parquet=digest(parquet), bytes_parquet=parquet.stat().st_size))
        del t
        rows = defaultdict(list)
        for batch in pq.ParquetFile(parquet).iter_batches(columns=COLUMNS, batch_size=50000):
            data = batch.filter(pc.is_in(batch[0], value_set=targets))
            for r in zip(*(a.to_pylist() for a in data.columns)):
                rows[r[0]].append(r)
        check(len(rows) == len(targets), "Faltan solicitudes")
        for code, lines in rows.items():
            headers = {r[2:6] for r in lines}
            check(len(headers) == 1, "Cabecera contradictoria")
            pub, close, unit, state = headers.pop()
            unit = normalize(unit) or None
            org, name, label, region = units.get(unit, (None, None, None, None))
            products = Counter(normalize(r[1]) for r in lines)
            actors, refs = defaultdict(set), defaultdict(set)
            invalid = 0
            for r in lines:
                person = alias(key, r[6])
                if person:
                    actors[person].add(r[7].lower())
                else:
                    invalid += 1
                if oc := normalize(r[8]):
                    refs[oc].add(r[9])
            flag, winner = selection(actors, invalid)
            raw_flag = flag
            if flag == "coherente" and state not in {"OC Emitida", "Proveedor seleccionado"}:
                flag, winner = "estado discordante", None
            request = dict(marca=raw_flag, solicitud=code, mes=period, publicada=pub, cierre=close, unidad=unit,
                           organismo=org, institucion=name, nombre_unidad=label, region=region,
                           estado=state, filas=len(lines), sin_id=invalid, participantes=len(actors),
                           codigos=len(products), seleccion=flag, elegida=winner, referencias=len(refs),
                           tamanos="|".join(sorted({r[10] for r in lines})),
                           repetidas_proyeccion=len(lines)-len(set(lines)))
            tables["solicitudes"].append(request)
            for p, n in sorted(products.items()):
                tables["productos"].append(dict(solicitud=code, producto=p, filas=n))
            for actor, flags in actors.items():
                tables["participaciones"].append(dict(solicitud=code, proveedor=actor,
                                                        marcas="|".join(sorted(flags))))
            for oc, values in refs.items():
                tables["referencias"].append(dict(solicitud=code, orden=oc, estado_cot="|".join(sorted(values))))
        print(period, len(rows), flush=True)


def orders(key, tables):
    """Se contrasta cada referencia y se recupera demanda AG independiente del enlace."""
    getcontext().prec = 50
    wanted = pa.array(sorted({r["orden"] for r in tables["referencias"]}))
    lists = [read_reference(REF / f, i, c) for f, i, c, _ in REFERENCES]
    cols = """Codigo ID FechaEnvio Estado CodigoUnidadCompra CodigoOrganismoPublico RutSucursal
    CodigoAbreviadoTipoOC TipoMonedaOC MontoTotalOC_PesosChilenos TotalNetoOC IDItem
    codigoProductoONU monedaItem totalLineaNeto""".split()
    seen = set()
    for path in sorted((SOURCE / "ordenes_de_compra").glob("202[56]-*.parquet")):
        if path.stem > END.strftime("%Y-%m"):
            continue
        probe = pq.read_table(path, columns=["Codigo", "codigoProductoONU", "CodigoAbreviadoTipoOC"])
        mask = pc.is_in(probe[0], value_set=wanted)
        if path.stem.startswith("2025"):
            mask = pc.or_(mask, pc.and_(pc.equal(probe[2], "AG"), pc.is_in(probe[1], value_set=pa.array(PRODUCTS))))
        ids = pc.unique(probe[0].filter(mask))
        tables["cortes_oc"].append(dict(mes=path.stem, etag=probe.schema.metadata[b"source_etag"].decode()))
        if not len(ids):
            continue
        groups = defaultdict(list)
        for batch in pq.ParquetFile(path).iter_batches(columns=cols, batch_size=40000):
            subset = batch.filter(pc.is_in(batch[0], value_set=ids))
            for row in zip(*(c.to_pylist() for c in subset.columns)):
                groups[row[0]].append(row)
        check(seen.isdisjoint(groups), "Orden repetida entre meses")
        seen.update(groups)
        for code, rows in groups.items():
            header = rows[0][:11]
            _, oid, sent, state, unit, org, raw, kind, cur, gross, head = header
            check(all(r[:11] == header for r in rows) and sent[:7] == path.stem, "Conflicto de OC")
            items = {normalize(r[11]) for r in rows}
            check("" not in items and len(items) == len(rows), "Clave de línea OC")
            nets = [number(r[14]) for r in rows]
            flagged = any(oid in ids_list or code in codes for ids_list, codes in lists)
            status = reason(flagged, gross, cur, any(r[13] != cur for r in rows), nets, number(head))
            if state not in STATES or kind != "AG":
                status = "fuera de actividad AG"
            tables["ordenes"].append(dict(orden=code, enviada=sent, estado=state, unidad=unit,
                                           organismo=org, proveedor=alias(key, raw), tipo=kind, filtro=status))
            for product in sorted(set(PRODUCTS) & {r[12] for r in rows}):
                value = sum(n for n, r in zip(nets, rows) if r[12] == product) if status == "incluida" else None
                tables["lineas_agrupadas"].append(dict(orden=code, producto=product, neto=value))
    check(len(tables["cortes_oc"]) == 23, "Se requieren 23 meses completos de OC")
