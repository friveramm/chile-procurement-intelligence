"""Genera docs/diccionario_datos.md desde el manifest de dbt (descripciones, pruebas y linaje).

Las descripciones viven en los YAML de dbt, que también declaran las pruebas. Este script solo las
presenta en Markdown para leerlas en GitHub sin abrir el sitio de `dbt docs serve`.
"""
import json
from collections import defaultdict

from chile_procurement.warehouse.referencias import ROOT

MANIFEST = ROOT / "dbt/target/manifest.json"
SALIDA = ROOT / "docs/diccionario_datos.md"
CAPAS = ["staging", "intermediate", "core", "marts", "auditoria"]


def texto(valor):
    return " ".join((valor or "").split()).replace("|", "\\|")


def generar():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    nodos = manifest["nodes"]
    modelos = {k: v for k, v in nodos.items() if v["resource_type"] == "model"}
    pruebas = defaultdict(list)
    for nodo in nodos.values():
        if nodo["resource_type"] != "test":
            continue
        nombre = (nodo.get("test_metadata") or {}).get("name") or nodo["name"]
        columna = nodo.get("column_name")
        for padre in nodo["depends_on"]["nodes"]:
            if padre in modelos:
                pruebas[padre].append(f"{nombre}({columna})" if columna else nombre)
    lineas = [
        "# Diccionario de datos",
        "",
        "Generado por `python -m chile_procurement.warehouse.diccionario` desde `dbt/target/manifest.json`. "
        "No se edita a mano: las descripciones se mantienen en los YAML de `dbt/models/`. "
        "Véase [la capa analítica](capa_analitica.md).",
        "",
    ]
    for capa in CAPAS:
        propios = sorted((v for v in modelos.values() if v["schema"] == capa), key=lambda v: v["name"])
        if not propios:
            continue
        lineas += [f"## Esquema `{capa}`", "", "| Modelo | Materialización | Descripción | Depende de |", "|---|---|---|---|"]
        for m in propios:
            padres = sorted({p.split(".")[-1] for p in m["depends_on"]["nodes"]})
            lineas.append(f"| `{m['name']}` | {m['config']['materialized']} | {texto(m['description'])} | "
                          f"{', '.join(padres)} |")
        lineas.append("")
        for m in propios:
            columnas = {n: c for n, c in m["columns"].items() if c.get("description")}
            uid = m["unique_id"]
            if not columnas and not pruebas[uid]:
                continue
            lineas += [f"### `{capa}.{m['name']}`", ""]
            if columnas:
                lineas += ["| Columna | Descripción |", "|---|---|"]
                lineas += [f"| `{n}` | {texto(c['description'])} |" for n, c in columnas.items()]
                lineas.append("")
            if pruebas[uid]:
                lineas += ["Pruebas: " + ", ".join(f"`{p}`" for p in sorted(set(pruebas[uid]))), ""]
    lineas += ["## Linaje", "", "```mermaid", "flowchart LR"]
    for capa in ["fuentes", "seeds", *CAPAS]:
        if capa == "fuentes":
            ids = [s for s in manifest["sources"]]
            etiqueta = lambda i: manifest["sources"][i]["source_name"] + "." + manifest["sources"][i]["name"]
        elif capa == "seeds":
            ids = [k for k, v in nodos.items() if v["resource_type"] == "seed" and "regresion" not in v["schema"]]
            etiqueta = lambda i: nodos[i]["name"]
        else:
            ids = [k for k, v in modelos.items() if v["schema"] == capa]
            etiqueta = lambda i: nodos[i]["name"]
        lineas.append(f"  subgraph {capa}")
        lineas += [f"    {i.replace('.', '_')}[{etiqueta(i)}]" for i in sorted(ids)]
        lineas.append("  end")
    for uid, m in sorted(modelos.items()):
        for padre in m["depends_on"]["nodes"]:
            if padre.startswith("seed.") and "regresion" in nodos[padre]["schema"]:
                continue
            lineas.append(f"  {padre.replace('.', '_')} --> {uid.replace('.', '_')}")
    lineas += ["```", ""]
    SALIDA.write_text("\n".join(lineas), encoding="utf-8")
    return len(modelos), sum(len(v) for v in pruebas.values())


if __name__ == "__main__":
    modelos, pruebas = generar()
    print(f"{SALIDA.relative_to(ROOT)}: {modelos} modelos y {pruebas} pruebas asociadas")
