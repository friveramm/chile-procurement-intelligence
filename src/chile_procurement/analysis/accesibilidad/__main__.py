"""Cálculo local a partir del corte anual de cotizaciones."""
import os
from pathlib import Path
from collections import defaultdict
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.parquet as pq

from chile_procurement.analysis.accesibilidad.base import DEST, check, orders, requests, secret
from chile_procurement.analysis.accesibilidad.metricas import analyze


def main():
    os.umask(0o077)
    key, tables = secret(), defaultdict(list)
    requests(key, tables)
    orders(key, tables)
    analyze(tables)
    DEST.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=DEST) as tmp:
        for name, rows in tables.items():
            data = pa.Table.from_pylist(rows)
            path = Path(tmp) / f"{name}.parquet"
            pq.write_table(data, path, compression="zstd")
            check(data.equals(pq.read_table(path)), "Fallo al releer " + name)
            print(name, len(rows))
        for path in Path(tmp).glob("*.parquet"):
            path.replace(DEST / path.name)


if __name__ == "__main__":
    main()
