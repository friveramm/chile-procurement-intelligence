import codecs
import csv
import hashlib
import io
import tempfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zipfile import ZipFile

import pyarrow as pa
import pyarrow.csv as arrow_csv
import pyarrow.parquet as pq

BASE_URL = "https://transparenciachc.blob.core.windows.net"
SERIES_FOLDERS = {"oc-da": "ordenes_de_compra", "lic-da": "licitaciones"}
SERIES = tuple(SERIES_FOLDERS)


def month_range(start, end):
    year, month = start
    while (year, month) <= end:
        yield year, month
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)


def csv_layout(sample, encoding):
    text = codecs.getincrementaldecoder(encoding)().decode(sample)
    names = next(csv.reader(io.StringIO(text), delimiter=";"), [])
    if len(names) < 2 or len(names) != len(set(names)) or not all(names):
        raise ValueError("El CSV no tiene una cabecera válida y única")
    return names


def convert_archive(archive_path, target, metadata, rejected_path):
    """Conserva los valores de origen como texto y comprime el Parquet con Zstandard."""
    for encoding in ("utf-8-sig", "cp1252", "iso-8859-1"):
        try:
            return write_parquet(archive_path, target, metadata, encoding, rejected_path)
        except UnicodeDecodeError:
            if encoding == "iso-8859-1":
                raise


def write_parquet(archive_path, target, metadata, encoding, rejected_path):
    rejected = []

    def keep_invalid_row(row):
        rejected.append((row.text, row.expected_columns, row.actual_columns))
        return "skip"

    with ZipFile(archive_path) as archive:
        members = [member for member in archive.infolist() if not member.is_dir()]
        if len(members) != 1 or not members[0].filename.lower().endswith(".csv"):
            raise ValueError("Se esperaba un único archivo CSV dentro del ZIP")
        member = members[0]
        with archive.open(member) as source:
            names = csv_layout(source.read(1024 * 1024), encoding)
        with archive.open(member) as source:
            batches = arrow_csv.open_csv(
                source,
                read_options=arrow_csv.ReadOptions(encoding=encoding, block_size=16 * 1024**2),
                parse_options=arrow_csv.ParseOptions(
                    delimiter=";", newlines_in_values=True, invalid_row_handler=keep_invalid_row
                ),
                convert_options=arrow_csv.ConvertOptions(
                    column_types={name: pa.string() for name in names},
                    strings_can_be_null=False,
                ),
            )
            if batches.schema.names != names:
                raise ValueError("La cabecera interpretada no coincide con la cabecera original")
            schema = batches.schema.with_metadata(
                metadata | {"csv_member": member.filename, "csv_encoding": encoding}
            )
            rows = 0
            with pq.ParquetWriter(target, schema, compression="zstd") as writer:
                for batch in batches:
                    writer.write_batch(batch)
                    rows += batch.num_rows
    with pq.ParquetFile(target) as parquet:
        if parquet.metadata.num_rows != rows or parquet.schema_arrow.names != names:
            raise ValueError("La estructura o el número de filas del Parquet no coincide con el CSV")
    if rejected:
        if not rows:
            raise ValueError("El CSV tiene filas rechazadas y ninguna fila válida")
        text, expected, actual = zip(*rejected, strict=True)
        quarantine = pa.table({
            "fila_csv": text, "columnas_esperadas": expected, "columnas_encontradas": actual,
        }).replace_schema_metadata(schema.metadata)
        pq.write_table(quarantine, rejected_path, compression="zstd")
    return rows, len(rejected)


def download_month(dataset, year, month, root):
    url = f"{BASE_URL}/{dataset}/{year}-{month}.zip"
    folder = SERIES_FOLDERS[dataset]
    target = root / folder / f"{year}-{month:02d}.parquet"
    target.parent.mkdir(parents=True, exist_ok=True)
    headers = {}
    if target.exists():
        with pq.ParquetFile(target) as parquet:
            metadata = parquet.schema_arrow.metadata or {}
        if metadata.get(b"source_url") != url.encode() or b"source_etag" not in metadata:
            raise ValueError(f"Se conserva el archivo existente sin procedencia verificable: {target}")
        headers["If-None-Match"] = metadata[b"source_etag"].decode()
    try:
        response = urlopen(Request(url, headers=headers), timeout=90)
    except HTTPError as error:
        with error:
            if error.code == 304 and headers:
                return "sin cambios"
            if error.code == 404:
                return "sin publicar (HTTP 404)"
            raise

    with response, tempfile.TemporaryDirectory(prefix=".ingesta-", dir=target.parent) as work:
        archive = Path(work) / "source.zip"
        staged = Path(work) / "output.parquet"
        digest = hashlib.sha256()
        with archive.open("wb") as output:
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
                digest.update(chunk)
        size = archive.stat().st_size
        expected_size = response.headers.get("Content-Length")
        if expected_size is not None and size != int(expected_size):
            raise ValueError("La descarga no coincide con el tamaño publicado")
        metadata = {
            "source_url": url,
            "source_etag": response.headers["ETag"],
            "source_last_modified": response.headers.get("Last-Modified", ""),
            "source_zip_sha256": digest.hexdigest(),
            "source_zip_bytes": str(size),
        }
        rejected_path = Path(work) / "rejected.parquet"
        rows, rejected = convert_archive(archive, staged, metadata, rejected_path)
        if rejected:
            rejected_name = f"{target.stem}-{digest.hexdigest()[:16]}.parquet"
            quarantine = root / "filas_con_errores" / folder / rejected_name
            quarantine.parent.mkdir(parents=True, exist_ok=True)
            rejected_path.replace(quarantine)
        staged.replace(target)
        report = f"{rows:,} filas | {size:,} bytes ZIP -> {target.stat().st_size:,} bytes Parquet"
        if rejected:
            report += f" | {rejected:,} filas con errores en {quarantine}"
        return report
