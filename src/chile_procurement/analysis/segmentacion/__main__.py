"""Piloto nacional de segmentación de órdenes de compra 2025."""
import argparse
from collections import defaultdict
from decimal import getcontext

import pyarrow as pa
import pyarrow.parquet as pq

from chile_procurement.analysis.segmentacion.base import PILOT, SOURCE, check, population
from chile_procurement.analysis.segmentacion.metricas import analyze

DEST = SOURCE.parents[1] / "processed/segmentacion/2025"


def export(sample, classes, dest):
    getcontext().prec = 50
    segments, controls, negatives, buyers, mapping, names, paths = sample
    tables = defaultdict(list)
    for cat in classes:
        for name, records in analyze(segments[cat], buyers, mapping, names, cat).items():
            tables[name].extend({"clase": cat, **r} for r in records)
        kind, first, second, third = next(iter(paths[cat]))
        tables["jerarquia"].append(dict(clase=cat, tipo=kind, nivel1=first, nivel2=second, nivel3=third))
    for channel, c in sorted(controls.items()):
        tables["cobertura_nacional"].append(dict(canal=channel, **{**c, "neto_sin_clase": c["neto_sin_clase"]}))
    for (cur, reason), counts in sorted(negatives.items()):
        tables["negativas"].append(dict(moneda=cur, motivo=reason, **counts))
    dest.mkdir(parents=True, exist_ok=True)
    for name, records in tables.items():
        keys = dict.fromkeys(k for row in records for k in row)
        table = pa.table({k: [r.get(k) for r in records] for k in keys})
        path = dest / f"{name}.parquet"
        pq.write_table(table, path, compression="zstd")
        check(table.equals(pq.read_table(path)), f"Lectura de {name}")
    return tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clases", nargs="+", default=PILOT)
    classes = tuple(dict.fromkeys(parser.parse_args().clases))
    sample = population(classes)
    dest = DEST if classes == PILOT else DEST / ("seleccion_" + "_".join(classes))
    export(sample, classes, dest)
