"""Verifica la base publicada: conversión decimal exhaustiva, auditorías y tamaño por tabla.

La conversión de DuckDB (macros creadas por dbt) se compara con number() y cents() de Python sobre
cada valor distinto del año. Así la precisión no se valida con la misma implementación que la produce.
"""
from decimal import Decimal

import duckdb

from chile_procurement.analysis.eda_ordenes_de_compra_2025 import SOURCE, cents
from chile_procurement.analysis.segmentacion.base import number
from chile_procurement.warehouse.construir import PUBLICADA

COLUMNAS = ("totalLineaNeto", "TotalNetoOC", "cantidad", "precioNeto")


def equivalencia_decimal(con):
    fuente = f"read_parquet('{SOURCE / 'ordenes_de_compra/2025-*.parquet'}')"
    resultado = {}
    for columna in COLUMNAS:
        filas = con.execute(f"select distinct {columna}, decimal_publicado({columna})::varchar from {fuente}").fetchall()
        malas = [raw for raw, duck in filas if number(raw) != (None if duck is None else Decimal(duck))]
        resultado[columna] = (len(filas), len(malas), malas[:5])
    filas = con.execute(f"""select distinct MontoTotalOC_PesosChilenos,
        coalesce(decimal_bruto(MontoTotalOC_PesosChilenos) > 0, false) from {fuente}""").fetchall()
    malas = [raw for raw, positivo in filas if (cents(raw) is not None) != positivo]
    resultado["MontoTotalOC_PesosChilenos (> 0)"] = (len(filas), len(malas), malas[:5])
    return resultado


def tamano_tablas(con):
    filas = []
    for esquema, tabla in con.execute("""select schema_name, table_name from duckdb_tables()
                                         order by estimated_size desc""").fetchall():
        bloques = con.execute(f"""select count(distinct block_id) from pragma_storage_info('{esquema}.{tabla}')
                                  where block_id >= 0""").fetchall()[0][0]
        filas.append((f"{esquema}.{tabla}", bloques * 256 / 1024))
    return sorted(filas, key=lambda x: -x[1])


def main():
    con = duckdb.connect(PUBLICADA, read_only=True, config={"memory_limit": "1GB", "threads": 2})
    print(con.sql("from auditoria.audit_construccion"))
    print("Equivalencia decimal DuckDB frente a Python (valores distintos del año):")
    for columna, (n, malas, muestra) in equivalencia_decimal(con).items():
        print(f"  {columna:<36} {n:>9,} distintos · {malas} diferencias {muestra if malas else ''}")
    for auditoria in ("audit_reconciliacion_segmentacion", "audit_reconciliacion_accesibilidad", "audit_cruce_demanda_ag"):
        print(auditoria, con.execute(f"""select list(resultado || ': ' || n order by resultado) from
            (select resultado, count(*) as n from auditoria.{auditoria} group by all)""").fetchall()[0][0])
    print("\nTamaño aproximado por tabla (MiB):")
    for nombre, mib in tamano_tablas(con)[:12]:
        print(f"  {nombre:<45} {mib:7.0f}")


if __name__ == "__main__":
    main()
