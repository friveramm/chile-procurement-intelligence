import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from chile_procurement.ingestion.chilecompra import SERIES, download_month, month_range


def parse_month(value):
    try:
        date = datetime.strptime(value, "%Y-%m")
    except ValueError as error:
        raise argparse.ArgumentTypeError("Formato esperado: AAAA-MM") from error
    return date.year, date.month


def main():
    now = datetime.now(ZoneInfo("America/Santiago"))
    parser = argparse.ArgumentParser(description="Descarga los datos masivos de ChileCompra en Parquet.")
    parser.add_argument("--desde", type=parse_month, default=(2025, 1))
    parser.add_argument("--hasta", type=parse_month, default=(now.year, now.month))
    parser.add_argument("--series", nargs="+", choices=SERIES, default=SERIES)
    parser.add_argument("--salida", type=Path, default=Path("data/raw/chilecompra"))
    parser.add_argument("--trabajadores", type=int, default=2)
    parser.add_argument("--cotizaciones-2025", action="store_true",
                        help="Ingresa solo el corte anual de Compra Ágil y su directorio oficial.")
    args = parser.parse_args()
    if args.cotizaciones_2025:
        import os
        from chile_procurement.ingestion.cotizaciones import ingest
        if (args.salida != Path("data/raw/chilecompra") or args.series != SERIES
                or args.desde != (2025, 1) or args.hasta != (now.year, now.month)):
            parser.error("El corte de cotizaciones usa sus propias fechas, fuentes y ruta")
        os.umask(0o077)
        ingest()
        return 0
    if args.desde > args.hasta:
        parser.error("--desde debe ser anterior o igual a --hasta")
    if args.trabajadores < 1:
        parser.error("--trabajadores debe ser mayor que cero")

    failures = 0
    unpublished = 0
    with ThreadPoolExecutor(max_workers=args.trabajadores) as executor:
        jobs = {
            executor.submit(download_month, dataset, year, month, args.salida):
            f"{dataset}/{year}-{month:02d}"
            for year, month in month_range(args.desde, args.hasta)
            for dataset in dict.fromkeys(args.series)
        }
        for job in as_completed(jobs):
            try:
                result = job.result()
                unpublished += result.startswith("sin publicar")
            except Exception as error:
                failures += 1
                result = f"error: {error}"
            print(f"{jobs[job]}: {result}", flush=True)
    print(f"{len(jobs) - failures - unpublished}/{len(jobs)} disponibles, "
          f"{unpublished} sin publicar, {failures} errores")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
