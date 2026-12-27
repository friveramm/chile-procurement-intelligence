"""Compara dos construcciones de la base analítica tabla por tabla (reproducibilidad).

- Columnas no DOUBLE (claves, recuentos, DECIMAL, texto y booleanos): igualdad exacta, fila por fila.
- Columnas DOUBLE: se unen las filas por sus columnas no DOUBLE y se informa la diferencia relativa
  máxima (absoluta para diferencia_relativa de las auditorías, cuyos valores son casi nulos). La suma en paralelo de coma flotante no es asociativa, por lo que puede variar en las
  últimas cifras entre ejecuciones. Se acepta hasta 1e-9.

Se comparan las tablas materializadas. Las vistas solo reflejan tablas o Parquet ya comparados.
Se excluye audit_construccion (fecha de ejecución). En las auditorías, los valores en texto de
métricas flotantes se tratan como DOUBLE.
"""
import argparse
from pathlib import Path

import duckdb

ESQUEMAS = ("referencias", "regresion", "intermediate", "core", "marts", "auditoria")
EXCLUIDAS = {"audit_construccion"}
TEXTO_NUMERICO = {"valor_piloto", "valor_modelo"}
# Diferencias entre valores casi nulos: se comparan en términos absolutos.
ABSOLUTAS = {"diferencia_relativa"}
TOLERANCIA = 1e-9


def columnas(con, esquema, tabla):
    filas = con.execute("""select column_name, data_type from information_schema.columns
                           where table_catalog = 'a' and table_schema = ? and table_name = ?
                           order by ordinal_position""", [esquema, tabla]).fetchall()
    dobles = [c for c, t in filas if t in ("DOUBLE", "FLOAT") or c in TEXTO_NUMERICO or c in ABSOLUTAS]
    return [c for c, _ in filas if c not in dobles], dobles


def comparar_tabla(con, esquema, tabla):
    exactas, dobles = columnas(con, esquema, tabla)
    lista = ", ".join(f'"{c}"' for c in exactas)
    a, b = f"a.{esquema}.{tabla}", f"b.{esquema}.{tabla}"
    filas_a, filas_b, solo_a, solo_b, claves = con.execute(f"""
        select (select count(*) from {a}), (select count(*) from {b}),
               (select count(*) from (select {lista} from {a} except all select {lista} from {b})),
               (select count(*) from (select {lista} from {b} except all select {lista} from {a})),
               (select count(*) from (select distinct {lista} from {a}))""").fetchall()[0]
    maxima, columna = 0.0, None
    if dobles and claves == filas_a:
        union = " and ".join(f'x."{c}" is not distinct from y."{c}"' for c in exactas)
        for c in dobles:
            escala = "1" if c in ABSOLUTAS else f'nullif(greatest(abs(x."{c}"::double), abs(y."{c}"::double)), 0)'
            valor = con.execute(f"""select max(abs(x."{c}"::double - y."{c}"::double) / {escala})
                                   from {a} as x join {b} as y on {union}
                                   where x."{c}" is distinct from y."{c}" """).fetchall()[0][0]
            if valor is not None and valor > maxima:
                maxima, columna = valor, c
    elif dobles:
        maxima, columna = float("nan"), "sin clave única"
    exacta = filas_a == filas_b and not solo_a and not solo_b
    return filas_a, exacta, maxima, columna


def comparar(base_a, base_b):
    con = duckdb.connect(config={"memory_limit": "1GB", "threads": 2})
    con.execute(f"attach '{base_a}' as a (read_only)")
    con.execute(f"attach '{base_b}' as b (read_only)")
    tablas = con.execute(f"""select table_schema, table_name from information_schema.tables
                             where table_catalog = 'a' and table_type = 'BASE TABLE'
                               and table_schema in {ESQUEMAS} order by 1, 2""").fetchall()
    fallas = 0
    print(f"{'relación':<50} {'filas':>10}  exactas  máx. dif. relativa DOUBLE")
    for esquema, tabla in tablas:
        if tabla in EXCLUIDAS:
            continue
        filas, exacta, maxima, columna = comparar_tabla(con, esquema, tabla)
        aceptada = exacta and (maxima <= TOLERANCIA)
        fallas += not aceptada
        detalle = f"{maxima:.1e} ({columna})" if columna else "0"
        print(f"{esquema + '.' + tabla:<50} {filas:>10,}  {'sí' if exacta else 'NO':<7}  {detalle}"
              f"{'' if aceptada else '  <- REVISAR'}")
    print(f"\n{len(tablas) - len(EXCLUIDAS) - fallas} tablas reproducibles, {fallas} con diferencias.")
    return int(bool(fallas))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base_a", type=Path)
    parser.add_argument("base_b", type=Path)
    args = parser.parse_args()
    raise SystemExit(comparar(args.base_a.resolve(), args.base_b.resolve()))
