"""Reproduce las tablas de demanda TI y su figura mensual desde DuckDB."""
from math import ceil
from pathlib import Path

import duckdb

from chile_procurement.analysis.segmentacion.figuras import figure

CONSULTAS = Path("dbt/analyses/dbeaver")
DESTINO = Path("data/processed/demanda_ti/2025")
BASE = Path("data/warehouse/chile_procurement.duckdb")
TABLAS = (
    "demanda_ti",
    "compradores_ti",
    "compradores_categoria_ti",
    "productos_ti",
    "ubicacion_compradores_ti",
    "demanda_mensual_ti",
    "demanda_mensual_compradores_ti",
)


def main():
    with duckdb.connect(str(BASE), read_only=True) as conexion:
        alcance = conexion.execute(
            (CONSULTAS / "09_alcance_ti.sql").read_text(encoding="utf-8")
        ).fetchone()
        conexion.execute((CONSULTAS / "10_demanda_ti.sql").read_text(encoding="utf-8"))
        filas, unicas = conexion.execute(
            "SELECT count(*), count(DISTINCT orden) FROM demanda_ti"
        ).fetchone()
        if filas != unicas or filas != alcance[-1]:
            raise ValueError("El detalle de demanda no reconcilia con el alcance TI")

        mensual = conexion.execute(
            "SELECT mes, ordenes, neto_ti_clp FROM demanda_mensual_ti ORDER BY mes"
        ).fetchall()
        if len(mensual) != 12 or any(mes is None or mes.year != 2025 for mes, _, _ in mensual):
            raise ValueError("La serie mensual debe cubrir los doce meses de 2025")
        if any(neto is None for _, _, neto in mensual):
            raise ValueError("La figura monetaria requiere neto observado en cada mes")
        DESTINO.mkdir(parents=True, exist_ok=True)
        for tabla in TABLAS:
            conexion.execute(
                f"COPY {tabla} TO ? (FORMAT PARQUET)", [str(DESTINO / f"{tabla}.parquet")]
            )

    meses = "Ene Feb Mar Abr May Jun Jul Ago Sep Oct Nov Dic".split()
    ordenes = [cantidad for _, cantidad, _ in mensual]
    miles_de_millones = [float(neto) / 1e9 for _, _, neto in mensual]
    figure(
        "demanda_ti_2025",
        "Diciembre lidera por órdenes y junio por monto",
        [
            ("Órdenes únicas por mes", meses, ceil(max(ordenes) / 2000) * 2000, [ordenes]),
            (
                "Neto TI · miles de millones de CLP",
                meses,
                ceil(max(miles_de_millones) / 40) * 40,
                [miles_de_millones],
            ),
        ],
        names=(),
        source="ChileCompra · Órdenes de 2025 · Neto observado de líneas TI en órdenes monetariamente elegibles",
    )


if __name__ == "__main__":
    main()
