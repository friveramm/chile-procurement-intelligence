"""Prepara las entradas Python de la capa analítica: referencias y alias de proveedores.

Reutiliza las funciones validadas de los pilotos. Las referencias quedan en Parquet y el mapeo
de alias en data/private/, que nunca se versiona. La clave HMAC no sale de Python.
"""
import hmac
import os
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from chile_procurement.analysis.tipos_ti_2025 import leer_sectores
from chile_procurement.analysis.accesibilidad.base import alias, secret
from chile_procurement.analysis.eda_ordenes_de_compra_2025 import REFERENCES, SOURCE, normalize, read_reference
from chile_procurement.analysis.segmentacion.base import PILOT, REF, catalog

ROOT = SOURCE.parents[2]
DESTINO = ROOT / "data/processed/referencias/2026-12-12"
PRIVADO = ROOT / "data/private/proveedores_oc_2025.parquet"


def escribir(tabla, ruta):
    """Escribe con reemplazo atómico para no dejar archivos a medio escribir."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_suffix(".tmp")
    pq.write_table(tabla, temporal, compression="zstd")
    temporal.replace(ruta)
    return tabla.num_rows


def catalogo():
    mapping, names, paths = catalog(PILOT)
    productos = pa.table({"producto": list(mapping), "clase": list(mapping.values()),
                          "nombre": [names[p] for p in mapping]})
    clases = sorted(paths.items())
    jerarquia = pa.table({
        "clase": [c for c, _ in clases],
        "rutas": [len(p) for _, p in clases],
        **{k: [sorted(p)[0][i] for _, p in clases] for i, k in enumerate(("tipo", "nivel1", "nivel2", "nivel3"))},
    })
    return productos, jerarquia


def excluidas():
    filas = []
    for archivo, campo_id, campo_codigo, _ in REFERENCES:
        ids, codigos = read_reference(REF / archivo, campo_id, campo_codigo)
        filas += [(archivo, "id", v) for v in sorted(ids)] + [(archivo, "codigo", v) for v in sorted(codigos)]
    return pa.table(dict(zip(("lista", "campo", "valor"), map(list, zip(*filas)))))


def proveedores(clave):
    """Un alias por código de proveedor (actor del piloto) y otro por RUT (enlace con cotizaciones).

    El prefijo separa los espacios de nombres, de modo que un código nunca coincide con un RUT.
    """
    pares = set()
    for ruta in sorted((SOURCE / "ordenes_de_compra").glob("2025-*.parquet")):
        tabla = pq.read_table(ruta, columns=["CodigoProveedor", "RutSucursal"])
        unicos = tabla.group_by(["CodigoProveedor", "RutSucursal"]).aggregate([])
        pares.update(zip(*(c.to_pylist() for c in unicos.columns)))
    codigos, ruts, claves, alias_rut = [], [], [], []
    for codigo, rut in sorted(pares):
        limpio = normalize(codigo)
        codigos.append(codigo)
        ruts.append(rut)
        claves.append(hmac.digest(clave, f"oc-codigo:{limpio}".encode(), "sha256").hex() if limpio else None)
        alias_rut.append(alias(clave, rut))
    return pa.table({"codigo_proveedor": codigos, "rut_sucursal": ruts,
                     "proveedor_key": claves, "rut_alias": alias_rut})


def preparar():
    os.umask(0o077)
    productos, jerarquia = catalogo()
    resumen = {
        "catalogo_producto": escribir(productos, DESTINO / "catalogo_producto.parquet"),
        "catalogo_clase": escribir(jerarquia, DESTINO / "catalogo_clase.parquet"),
        "oc_excluidas": escribir(excluidas(), DESTINO / "oc_excluidas.parquet"),
    }
    sectores = pa.table(dict(zip(("organismo", "sector"), map(list, zip(*leer_sectores())))))
    resumen["directorio_sectores"] = escribir(sectores, DESTINO / "directorio_sectores.parquet")
    mapeo = proveedores(secret())
    codigos = {normalize(c) for c in mapeo["codigo_proveedor"].to_pylist()} - {""}
    if pc.count_distinct(mapeo["proveedor_key"]).as_py() != len(codigos):
        raise ValueError("Cada código de proveedor debe tener un alias único")
    resumen["proveedores_oc_2025 (privado)"] = escribir(mapeo, PRIVADO)
    return resumen


if __name__ == "__main__":
    for nombre, filas in preparar().items():
        print(f"{nombre}: {filas:,} filas")
