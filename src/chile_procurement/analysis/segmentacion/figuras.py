"""Figuras estáticas del informe nacional, sin recursos externos."""
from xml.etree import ElementTree

import pyarrow.parquet as pq

from chile_procurement.analysis.segmentacion.base import PILOT, SOURCE
from chile_procurement.analysis.segmentacion.__main__ import DEST

OUT = SOURCE.parents[2] / "docs/figuras"
COLORS = ("#00736c", "#a63d0b")


def label(x, y, text, size=14, anchor="start", color="#192e48", weight=400):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{text}</text>')


def figure(file, title, panels, names=("Suministros de impresión", "Comedor y banquetes"),
           source="ChileCompra · Órdenes enviadas en 2025 · Chile · Neto conciliado en CLP y actividad aceptada o con recepción conforme"):
    xml = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="410" '
           'viewBox="0 0 1040 410" font-family="DejaVu Sans,sans-serif">',
           f'<title>{title}</title>', '<rect width="1040" height="410" fill="#fff"/>',
           label(25, 35, title, 21, weight=700)]
    for i, name in enumerate(names):
        x = 25+i*270
        xml += [f'<circle cx="{x+5}" cy="64" r="5" fill="{COLORS[i]}"/>',
                label(x+17, 69, name, 15, color=COLORS[i], weight=700)]
    for panel, (heading, ticks, limit, series) in enumerate(panels):
        start = 74 + panel*510
        xml.append(label(start, 109, heading, 16, weight=700))
        for i in range(5):
            y = 322-i*47
            xml += [f'<path d="M{start} {y}h405" stroke="#dae2eb"/>',
                    label(start-10, y+5, f"{limit*i/4:,.0f}".replace(",", "."), 13, "end")]
        for i, tick in enumerate(ticks):
            xml.append(label(start+i*405/(len(ticks)-1), 346, tick, 12, "middle"))
        for idx, values in enumerate(series):
            if max(values) > limit:
                raise ValueError("Actualizar escala del gráfico")
            points = [(start+i*405/(len(values)-1), 322-v*188/limit) for i, v in enumerate(values)]
            coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
            color = COLORS[idx]
            dash = ' stroke-dasharray="7 4"' if idx else ""
            xml.append(f'<polyline points="{coords}" stroke="{color}" stroke-width="3" fill="none"{dash}/>')
            for x, y in points:
                xml.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.6" fill="{color}"/>')
    xml += [label(25, 389, source, 13), "</svg>"]
    content = "\n".join(xml)
    ElementTree.fromstring(content)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{file}.svg").write_text(content, encoding="utf-8")


def draw():
    data = pq.read_table(DEST / "mensual.parquet").to_pylist()
    suppliers = pq.read_table(DEST / "proveedores.parquet").to_pylist()
    months = "E F M A M J J A S O N D".split()
    demand, shares = [], []
    for field, title, maximum, scale in [("neto", "Neto mensual · millones de CLP", 8000, 1e6),
                                          ("ordenes", "Órdenes distintas por mes", 4000, 1)]:
        series = [[float(r[field])/scale for r in data if r["clase"] == cat] for cat in PILOT]
        demand.append((title, months, maximum, series))
    for field, title in [("cuota_clp", "Porcentaje acumulado del neto"),
                         ("cuota_oc", "Porcentaje acumulado de órdenes")]:
        series = []
        for cat in PILOT:
            weights = sorted([r[field] or 0 for r in suppliers if r["clase"] == cat], reverse=True)
            series.append([100*sum(weights[:n]) for n in range(1, 11)])
        shares.append((title, range(1, 11), 48, series))
    figure("demanda", "Los máximos de monto y frecuencia ocurren en meses distintos", demand)
    figure("concentracion", "Cuota acumulada al incluir de uno a diez proveedores líderes por indicador", shares)


if __name__ == "__main__":
    draw()
