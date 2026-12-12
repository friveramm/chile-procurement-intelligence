"""Comparaciones del informe anual, sin nombres ni microdatos de proveedores."""
from xml.etree import ElementTree

import pyarrow.parquet as pq

from chile_procurement.analysis.accesibilidad.base import DEST, PRODUCTS
from chile_procurement.analysis.segmentacion.figuras import COLORS, OUT, figure, label


def buyers():
    rows = pq.read_table(DEST / "organismo.parquet").to_pylist()
    title = "Organismos con mayor neto vinculado en cada producto"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="684" viewBox="0 0 1040 684" font-family="DejaVu Sans,sans-serif">',
           f'<title>{title}</title>', '<rect width="1040" height="684" fill="white"/>',
           label(25, 33, title, 22, weight=700),
           label(25, 60, "Cada barra mide el neto de las OC verificadas. La mediana incluye las solicitudes con participantes identificables.", 14)]
    names = {"7251":"Universidad de Chile", "84480":"Municipalidad de Talca",
             "6925":"Gendarmería de Chile", "87187":"Municipalidad de Los Ángeles",
             "7406":"Hospital San José", "6958":"Subsecretaría de Educación",
             "212299":"Universidad de Santiago de Chile", "126109":"U. Tecnológica Metropolitana",
             "99805":"Universidad del Bío-Bío"}
    for j, product in enumerate(PRODUCTS):
        y, color = 105+j*272, COLORS[j]
        for x, header in [(25, ("Tóner","Catering")[j]), (333,"Neto · millones CLP"),
                          (775,"OC con neto"), (869,"Solicitudes"), (993,"Mediana")]:
            svg.append(label(x, y, header, 14, "start" if x<700 else "end", color, 700))
        part = [r for r in rows if r["producto"] == product and r["organismo"] and r["neto_vinculado"]]
        for i, r in enumerate(sorted(part, key=lambda r:-r["neto_vinculado"])[:5]):
            v = float(r["neto_vinculado"])/1e6
            if v > 800:
                raise ValueError("Actualizar la escala")
            width = v*0.41
            pos = y+38+i*44
            svg.extend([label(25,pos,names[r["organismo"]],15),
                        f'<rect x="333" y="{pos-14}" width="{width:.2f}" height="17" rx="3" fill="{color}"/>',
                        label(343+width,pos,f"{v:.1f}".replace(".",","),14,weight=700)])
            for x,k in [(775,"valorizadas"),(869,"n"),(993,"p50")]:
                svg.append(label(x,pos,f"{r[k]:,.0f}".replace(",","."),15,"end"))
    svg.extend([label(25,650,"ChileCompra · Compra Ágil · Chile 2025 · Un código por solicitud · Mediana de participantes por solicitud",13),
                label(25,671,"Las dos series usan la misma escala monetaria. La actividad de órdenes incluye seguimiento hasta noviembre de 2026.",13), "</svg>"])
    xml = "\n".join(svg)
    ElementTree.fromstring(xml)
    (OUT / "compradores_ag.svg").write_text(xml,encoding="utf-8")


def draw():
    data = pq.read_table(DEST / "mes.parquet").to_pylist()
    panels = []
    for key, name, limit, factor in [("p50","Mediana de participantes",16,1),
                                      ("fraccion_uno","Solicitudes con un participante (%)",36,100)]:
        series = []
        for product in PRODUCTS:
            by_month = {r["mes"]:r[key] for r in data if r["poblacion"]=="unico" and r["producto"]==product}
            series.append([factor*by_month[f"2025-{m:02}"] for m in range(1,13)])
        panels.append((name,"E F M A M J J A S O N D".split(),limit,series))
    figure("intensidad_ag","En catering, la mediana bajó de seis participantes en enero a dos en diciembre",
           panels, ("Tóner","Catering"),
           "ChileCompra · Compra Ágil · Chile 2025 · Mes de publicación · Solicitudes respondidas de un código con identificación completa")
    buyers()


if __name__ == "__main__":
    draw()
