"""Corte anual de Compra Ágil. Se conserva cada ZIP sin sobrescribirlo."""
import codecs
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

from chile_procurement.ingestion.chilecompra import BASE_URL, csv_layout

ROOT = Path("data/raw/chilecompra")
COT = ROOT / "cotizaciones_compra_agil"
DIRECTORY = ROOT / "referencias/2026-12-12/Instituciones_compradoras.zip"
MAY = "1469e65b8e98899f3e66ceea559f3f5b6f455c60a5511af2f2e7a54c87f91765"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fetch(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    record = path.with_suffix(".json")
    url = f"{BASE_URL}/{'oc-da' if path == DIRECTORY else 'trnspchc'}/{path.name}"
    if path.exists() and record.exists():
        info = json.loads(record.read_text(encoding="utf-8"))
        if info["url"] != url or info["sha256"] != digest(path):
            raise ValueError(f"Fuente local modificada: {path.name}")
        return info
    with TemporaryDirectory(dir=path.parent) as tmp:
        staged = Path(tmp) / path.name
        if path.exists():
            if path.name != "COT_2025-05.zip" or digest(path) != MAY:
                raise ValueError(f"ZIP previo sin versión comprobada: {path.name}")
            info = dict(fecha="2026-12-12", origen="diagnóstico de mayo", etag=None, modificado=None)
        else:
            if record.exists():
                raise ValueError(f"Falta el original de {record.name}")
            with urlopen(url, timeout=120) as response, staged.open("wb") as out:
                while block := response.read(1024**2):
                    out.write(block)
                if out.tell() != int(response.headers["Content-Length"]):
                    raise ValueError("Descarga incompleta")
                info = dict(fecha=datetime.now(timezone.utc).isoformat(),
                            etag=response.headers["ETag"], modificado=response.headers["Last-Modified"])
            with ZipFile(staged) as archive:
                if not archive.namelist():
                    raise ValueError("ZIP vacío")
            os.link(staged, path)
        info.update(url=url, sha256=digest(path), bytes=path.stat().st_size)
        meta = Path(tmp) / "meta.json"
        meta.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        os.link(meta, record)
        print(path.name, info["bytes"], flush=True)
        return info


def sources():
    paths = [COT / f"COT_2025-{i:02}.zip" for i in range(1, 13)]
    return [DIRECTORY, *paths]


def download():
    with ThreadPoolExecutor(max_workers=3) as workers:
        jobs = [workers.submit(fetch, p) for p in sources()]
        for job in jobs:
            job.result()


BASE = """RazonSocialUnidaddeCompra NombreUnidaddeCompra RUTUnidaddeCompra CodigoUnidaddeCompra
CodigoCotizacion NombreCotizacion DescripcionCotizacion DireccionEntrega Region FechaPublicacionParaCotizar
FechaCierreParaCotizar PlazoEntrega MontoTotalDisponble ProductoCotizado CodigoProducto NombreProductoGenerico
CantidadSolicitada Estado NOMBRECONTACTO RazonSocialProveedor RUTProveedor Tamano DetalleCotizacion
ProveedorSeleccionado moneda MontoTotal NombreCriterio CodigoOC EstadoOC MotivoCancelacion""".split()
EXTRA = ["NombreOOPP", "FechaAceptacionOCProveedor", "ConsideraRequisitosMedioambientales",
         "ConsideraRequisitosImpactoSocialEconomico"]


def convert(path):
    import pyarrow as pa
    import pyarrow.csv as csv
    import pyarrow.parquet as pq

    meta = fetch(path)
    month = int(path.stem[-2:])
    fields = BASE + (EXTRA if month >= 10 else [])
    target = path.with_suffix(".parquet")
    if target.exists():
        data = pq.ParquetFile(target)
        if (data.schema_arrow.metadata[b"sha256"].decode() != meta["sha256"]
                or data.schema_arrow.names != fields or not data.metadata.num_rows):
            raise ValueError("El Parquet corresponde a otra versión")
        return data.metadata.num_rows
    with ZipFile(path) as archive, TemporaryDirectory(dir=path.parent) as tmp:
        staged = Path(tmp) / target.name
        members = sorted(archive.namelist())
        encodings = {}
        for member in members:
            if not member.lower().endswith(".csv"):
                raise ValueError("Miembro inesperado")
            with archive.open(member) as stream:
                sample = stream.read(65536)
            try:
                codecs.getincrementaldecoder("utf-8-sig")().decode(sample)
                encoding = "utf-8-sig"
            except UnicodeError:
                encoding = "iso-8859-1"
            if set(csv_layout(sample, encoding)) != set(fields):
                raise ValueError(f"Esquema inesperado en {member}")
            encodings[member] = encoding
        info = dict(meta, miembros=encodings, version=2 if month >= 10 else 1)
        schema = pa.schema([(key, pa.string()) for key in fields],
                           metadata={k: str(v) for k, v in info.items()})
        rows = 0
        with pq.ParquetWriter(staged, schema, compression="zstd") as out:
            for member, encoding in encodings.items():
                with archive.open(member) as stream:
                    batches = csv.open_csv(
                        stream, read_options=csv.ReadOptions(encoding=encoding, block_size=8*1024**2),
                        parse_options=csv.ParseOptions(delimiter=";", newlines_in_values=True),
                        convert_options=csv.ConvertOptions(include_columns=fields, strings_can_be_null=False,
                                                           column_types={k: pa.string() for k in fields}))
                    for batch in batches:
                        rows += batch.num_rows
                        out.write_batch(batch)
        with pq.ParquetFile(staged) as parquet:
            if not rows or parquet.metadata.num_rows != rows or parquet.schema_arrow.names != fields:
                raise ValueError("No se validó el Parquet")
        os.link(staged, target)
        return rows


def ingest():
    download()
    for path in sources()[1:]:
        print(path.name, convert(path), flush=True)
