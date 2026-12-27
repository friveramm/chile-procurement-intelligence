"""Contrasta la publicación TI con el corte Parquet previo y los filtros con Python."""
from collections import defaultdict
from decimal import Decimal, localcontext
from pathlib import Path

import pyarrow.parquet as pq

from chile_procurement.dashboard.consultas import conectar, consultar

REFERENCIA = Path("data/processed/demanda_ti/2025")


def indicadores(registros):
    ordenes = {r["orden"] for r in registros}
    con_neto = [r for r in registros if r["neto_ti_clp"] is not None]
    with localcontext() as ctx:
        ctx.prec = 50
        neto = sum((r["neto_ti_clp"] for r in con_neto), Decimal(0)) if con_neto else None
    return {
        "ordenes": len(ordenes),
        "entidades": len({r["organismo"] for r in registros if r["organismo"] is not None}),
        "ordenes_con_neto": len({r["orden"] for r in con_neto}),
        "ordenes_con_comuna": len({r["orden"] for r in registros if r["comuna_codigo"] is not None}),
        "neto": neto,
    }


def iguales(esperado, resultado, nombre):
    observado = {k: resultado[k] for k in esperado}
    if esperado != observado:
        raise ValueError(f"Diferencia en {nombre}: {esperado} frente a {observado}")


def main():
    previo = pq.read_table(REFERENCIA / "demanda_ti.parquet").to_pylist()
    productos_previos = pq.read_table(REFERENCIA / "productos_ti.parquet").to_pylist()
    with conectar() as con:
        detalle = con.sql("""
            SELECT orden, organismo, unidad, tipo_institucional, producto, region_codigo,
                   comuna_codigo, fecha_envio, neto_ti_clp
            FROM marts.detalle_tipo_ti
        """).to_arrow_table().to_pylist()
        if len({(r['orden'], r['producto']) for r in detalle}) != len(detalle):
            raise ValueError("Pares de orden y producto repetidos")
        iguales(indicadores(previo), consultar(con, {})["total"], "corte nacional previo")
        por_producto = defaultdict(list)
        por_orden = defaultdict(list)
        for r in detalle:
            por_producto[r["producto"]].append(r)
            por_orden[r["orden"]].append(r)
        if set(por_orden) != {r["orden"] for r in previo}:
            raise ValueError("Cambió el conjunto de órdenes respecto al corte previo")
        for r in previo:
            iguales(indicadores([r]), indicadores(por_orden[r["orden"]]), r["orden"])
        if set(por_producto) != {r["producto"] for r in productos_previos}:
            raise ValueError("Cambió la cobertura de productos respecto al corte previo")
        for r in productos_previos:
            i = indicadores(por_producto[r["producto"]])
            iguales({"ordenes": r["ordenes"], "entidades": r["organismos"],
                     "ordenes_con_neto": r["ordenes_con_neto"], "neto": r["neto_ti_clp"]}, i, r["producto"])

        # Los indicadores se recomputan con conjuntos y Decimal, independientemente del SQL del dashboard.
        filtros = [
            {}, {"tipo": "Universidades estatales", "producto": "43211503", "region": "08"},
            {"tipo": "Municipalidades", "producto": "43211503", "region": "08"},
            {"tipo": "Sector salud", "producto": "43211503", "region": "08", "mes": "2"},
            {"comuna": "__sin_dato__"}, {"producto": "inexistente"},
        ]
        campos = {"tipo": "tipo_institucional", "producto": "producto", "region": "region_codigo", "comuna": "comuna_codigo"}
        for corte in filtros:
            registros = detalle
            for clave, valor in corte.items():
                if clave == "mes":
                    registros = [r for r in registros if str(r["fecha_envio"].month) == valor]
                else:
                    esperado = None if valor == "__sin_dato__" else valor
                    registros = [r for r in registros if r[campos[clave]] == esperado]
            resultado = consultar(con, corte)
            iguales(indicadores(registros), resultado["total"], corte)
            for mes in range(1, 13):
                esperado = indicadores([r for r in registros if r["fecha_envio"].month == mes])
                iguales(esperado, resultado["mensual"][mes - 1], (corte, mes))
        items = con.sql("""
            SELECT orden, item, organismo, producto, comuna_codigo, neto_ti_clp,
                   naturaleza, renovacion, concepto_cobro, composicion, proveedor_key
            FROM marts.detalle_lineas_ti
        """).to_arrow_table().to_pylist()
        if len({(r["orden"], r["item"]) for r in items}) != len(items):
            raise ValueError("Ítems repetidos tras añadir evidencia del contrato")
        iguales(indicadores(previo), indicadores(items), "naturaleza: total nacional")
        modalidades = defaultdict(list)
        for r in items:
            modalidades[r["naturaleza"]].append(r)
        for modalidad, registros in modalidades.items():
            corte = consultar(con, {"naturaleza": modalidad})
            iguales({**indicadores(registros), "items": len(registros)}, corte["total"], modalidad)
        corte = {"producto": "43212110", "naturaleza": "Arriendo", "cobro": "Cargo variable"}
        registros = [r for r in items if r["producto"] == corte["producto"] and
                     r["naturaleza"] == corte["naturaleza"] and r["concepto_cobro"] == corte["cobro"]]
        iguales({**indicadores(registros), "items": len(registros)}, consultar(con, corte)["total"], corte)
        print(f"Naturaleza: {len(items):,} ítems únicos, seis modalidades y filtro de cargo variable: OK")
        compuesto = [r for r in items if r["producto"] == "43211706" and r["composicion"] == "Compuesto detectado"]
        iguales({**indicadores(compuesto), "items": len(compuesto)}, consultar(con, {"producto": "43211706", "composicion": "Compuesto detectado"})["total"], "teclados compuestos")
        base_vendedores = con.execute("""
            SELECT l.orden, l.item, f.proveedor_key, l.neto_elegible
            FROM marts.lineas_ti l JOIN core.fct_oc f USING (orden)
        """).fetchall()
        if {(o, i): (v, n) for o, i, v, n in base_vendedores} != {(r["orden"], r["item"]): (r["proveedor_key"], r["neto_ti_clp"]) for r in items}:
            raise ValueError("El ranking perdió actores o montos originales")
        por_vendedor = defaultdict(list)
        for r in items:
            por_vendedor[r["proveedor_key"]].append(r)
        ranking = consultar(con, {"nivel": "vendedor", "metrica": "neto"})
        if ranking["cantidad"] != len(por_vendedor):
            raise ValueError("Cambió el número de proveedores identificados")
        for r in ranking["detalle"]:
            iguales(indicadores(por_vendedor[r["codigo"]]), r, "ranking de vendedor")
        print(f"Composición y {len(por_vendedor):,} vendedores: conciliación íntegra por ítem y primeros 50 del ranking OK")
        print(f"Corte previo orden por orden, {len(por_producto)} productos y {len(filtros)} filtros con sus 12 meses: OK")
        print(f"{len(detalle):,} pares únicos orden-producto; {len(previo):,} órdenes de referencia")


if __name__ == "__main__":
    main()
