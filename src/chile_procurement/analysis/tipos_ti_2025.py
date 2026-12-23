"""Consulta el estudio por tipo institucional sin persistir resultados."""
import argparse
import csv
import io
import sys
from pathlib import Path
from zipfile import ZipFile

import duckdb

from chile_procurement.analysis.demanda_ti_2025 import BASE, CONSULTAS

DIRECTORIO = Path("data/raw/chilecompra/referencias/2026-12-12/Instituciones_compradoras.zip")
TABLAS = (
    "clasificacion_ti",
    "detalle_tipo_ti",
    "resumen_tipo_ti",
    "mensual_tipo_ti",
    "territorial_tipo_ti",
    "productos_tipo_ti",
)


def leer_sectores():
    with ZipFile(DIRECTORIO) as archivo:
        with io.TextIOWrapper(archivo.open("Instituciones_compradoras.csv"), encoding="utf-8-sig") as stream:
            filas = csv.DictReader(stream, delimiter=";")
            sectores = {(r["Codigo Institución"].strip(), r["Sector"].strip()) for r in filas}
    return sorted((codigo, sector) for codigo, sector in sectores if codigo and sector)


def cargar_estudio(conexion):
    for nombre in ("09_alcance_ti", "10_demanda_ti"):
        conexion.execute((CONSULTAS / f"{nombre}.sql").read_text(encoding="utf-8"))
    conexion.execute("CREATE TEMP TABLE directorio_sectores (organismo VARCHAR, sector VARCHAR)")
    conexion.executemany("INSERT INTO directorio_sectores VALUES (?, ?)", leer_sectores())
    conexion.execute((CONSULTAS / "11_tipos_institucionales_ti.sql").read_text(encoding="utf-8"))


def verificar(conexion):
    categorias = conexion.execute(
        "SELECT count(*), count(DISTINCT organismo) FROM clasificacion_ti"
    ).fetchone()
    if categorias[0] != categorias[1]:
        raise ValueError("La clasificación debe tener una fila por organismo")

    referencia = conexion.execute(
        "SELECT count(*), sum(neto_ti_clp) FROM demanda_ti"
    ).fetchone()
    comprobacion = conexion.execute("""
        SELECT count(DISTINCT orden), sum(neto_ti_clp), count(*), count(DISTINCT (orden, producto))
        FROM detalle_tipo_ti
    """).fetchone()
    if comprobacion[:2] != referencia or comprobacion[2] != comprobacion[3]:
        raise ValueError("El detalle por tipo no conserva las órdenes y montos de referencia")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vista", choices=TABLAS, default="resumen_tipo_ti")
    parser.add_argument("--tipo")
    for campo in ("organismo", "unidad", "orden", "rubro", "producto", "region", "comuna"):
        parser.add_argument(f"--{campo}", help="Filtro del detalle por código, excepto el rubro")
    parser.add_argument("--mes", type=int, choices=range(1, 13), help="Mes de envío del detalle")
    args = parser.parse_args()
    filtros = {
        "organismo": args.organismo, "unidad": args.unidad, "orden": args.orden,
        "rubro": args.rubro, "producto": args.producto,
        "region_codigo": args.region, "comuna_codigo": args.comuna,
        "month(fecha_envio)": args.mes,
    }
    activos = [(columna, valor) for columna, valor in filtros.items() if valor is not None]
    if activos and args.vista != "detalle_tipo_ti":
        parser.error("Los filtros de detalle requieren --vista detalle_tipo_ti")
    if args.tipo:
        activos.append(("tipo_institucional", args.tipo))

    with duckdb.connect(str(BASE), read_only=True) as conexion:
        cargar_estudio(conexion)
        verificar(conexion)
        consulta = f"SELECT * FROM {args.vista}"
        if activos:
            consulta += " WHERE " + " AND ".join(f"{columna} = ?" for columna, _ in activos)
        resultado = conexion.execute(consulta, [valor for _, valor in activos])
        salida = csv.writer(sys.stdout)
        salida.writerow(campo[0] for campo in resultado.description)
        while filas := resultado.fetchmany(1000):
            salida.writerows(filas)


if __name__ == "__main__":
    main()
