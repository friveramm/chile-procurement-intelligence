"""Congela los agregados de los pilotos como seeds de dbt para las pruebas de regresión.

Solo se exportan tablas agregadas sin identificadores de proveedores ni de órdenes. Los decimales
se escriben como texto exacto y los flotantes con repr, que se recupera sin pérdida al leerlos.
"""
import csv
from decimal import Decimal

import pyarrow.parquet as pq

from chile_procurement.warehouse.referencias import ROOT

SEEDS = ROOT / "dbt/seeds/regresion"
TABLAS = {
    "seg_segmentos": "segmentacion/2025/segmentos",
    "seg_mensual": "segmentacion/2025/mensual",
    "seg_mecanismos": "segmentacion/2025/mecanismos",
    "seg_productos": "segmentacion/2025/productos",
    "seg_cobertura_nacional": "segmentacion/2025/cobertura_nacional",
    "acc_anual": "accesibilidad/2025/anual",
    "acc_mes": "accesibilidad/2025/mes",
    "acc_region": "accesibilidad/2025/region",
    "acc_comparacion_hhi": "accesibilidad/2025/comparacion_hhi",
}


def texto(valor):
    if valor is None:
        return ""
    if isinstance(valor, float):
        return repr(valor)
    if isinstance(valor, Decimal):
        return format(valor, "f")
    return str(valor)


def exportar():
    SEEDS.mkdir(parents=True, exist_ok=True)
    for nombre, origen in TABLAS.items():
        tabla = pq.read_table(ROOT / f"data/processed/{origen}.parquet")
        with (SEEDS / f"{nombre}.csv").open("w", newline="", encoding="utf-8") as salida:
            escritor = csv.writer(salida, lineterminator="\n")
            escritor.writerow(tabla.column_names)
            for fila in tabla.to_pylist():
                escritor.writerow(texto(v) for v in fila.values())
        print(f"{nombre}: {tabla.num_rows} filas")


if __name__ == "__main__":
    exportar()
