"""Construye y publica la base analítica DuckDB con dbt.

1. Prepara en Python las referencias y los alias de proveedores (referencias.py).
2. Ejecuta `dbt build` (seeds, modelos y pruebas) y `dbt docs generate` sobre un archivo en
   data/warehouse/.construccion/, con el mismo nombre que el publicado para que las referencias
   internas de dbt ("base"."esquema"."tabla") sigan siendo válidas.
3. Solo si todo pasa, reemplaza de forma atómica data/warehouse/chile_procurement.duckdb.

Las conexiones abiertas en DBeaver siguen leyendo la versión anterior hasta reconectarse.
Requiere el entorno .venv-dbt.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from chile_procurement.warehouse.referencias import ROOT, preparar

DBT_DIR = ROOT / "dbt"
WAREHOUSE = ROOT / "data/warehouse"
PUBLICADA = WAREHOUSE / "chile_procurement.duckdb"
CONSTRUCCION = WAREHOUSE / ".construccion" / PUBLICADA.name
ANTERIOR = WAREHOUSE / "chile_procurement.anterior.duckdb"


def dbt(*argumentos, entorno):
    comando = [sys.executable, "-m", "dbt.cli.main", *argumentos, "--project-dir", str(DBT_DIR), "--profiles-dir", str(DBT_DIR)]
    return subprocess.run(comando, cwd=DBT_DIR, env=entorno).returncode


def pico_memoria_mib():
    """Devuelve el pico de memoria de los subprocesos, o None en Windows, que carece de `resource`."""
    try:
        import resource
    except ImportError:
        return None
    pico = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    # macOS informa bytes y Linux informa KiB.
    return pico / (1024**2 if sys.platform == "darwin" else 1024)


def resumen_ejecucion():
    resultados = json.loads((DBT_DIR / "target/run_results.json").read_text(encoding="utf-8"))["results"]
    estados, lentos = {}, []
    for r in resultados:
        tipo = r["unique_id"].split(".")[0]
        estados.setdefault(tipo, {}).setdefault(r["status"], 0)
        estados[tipo][r["status"]] += 1
        lentos.append((r["execution_time"], r["unique_id"].split(".")[-1]))
    return estados, sorted(lentos, reverse=True)[:8]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--vars", default="{}", help="Variables de dbt en YAML, por ejemplo '{umbral_mediana_n: 30}'")
    parser.add_argument("--conservar-anterior", action="store_true",
                        help="Conserva la base publicada previa como chile_procurement.anterior.duckdb")
    parser.add_argument("--sin-docs", action="store_true", help="Omite dbt docs generate")
    args = parser.parse_args()
    os.umask(0o077)

    inicio = time.perf_counter()
    for nombre, filas in preparar().items():
        print(f"Referencias · {nombre}: {filas:,} filas", flush=True)
    t_referencias = time.perf_counter() - inicio

    CONSTRUCCION.parent.mkdir(parents=True, exist_ok=True)
    for residuo in (CONSTRUCCION, CONSTRUCCION.with_name(CONSTRUCCION.name + ".wal")):
        residuo.unlink(missing_ok=True)
    entorno = os.environ | {"CPI_RAIZ": ROOT.as_posix(), "CPI_DUCKDB_PATH": CONSTRUCCION.as_posix()}

    t0 = time.perf_counter()
    codigo = dbt("build", "--vars", args.vars, entorno=entorno)
    t_build = time.perf_counter() - t0
    estados, lentos = resumen_ejecucion()
    if codigo != 0:
        print(f"\ndbt build falló ({estados}). Se conserva la base publicada sin cambios.")
        print(f"Archivo fallido para diagnóstico: {CONSTRUCCION.relative_to(ROOT)}")
        return codigo
    if not args.sin_docs and dbt("docs", "generate", "--vars", args.vars, entorno=entorno) != 0:
        print("dbt docs generate falló. Se conserva la base publicada sin cambios.")
        return 1
    if CONSTRUCCION.with_name(CONSTRUCCION.name + ".wal").exists():
        raise RuntimeError("La base construida tiene un WAL pendiente: no se publica")

    if args.conservar_anterior and PUBLICADA.exists():
        ANTERIOR.unlink(missing_ok=True)
        os.link(PUBLICADA, ANTERIOR)
    os.replace(CONSTRUCCION, PUBLICADA)
    shutil.rmtree(WAREHOUSE / "tmp", ignore_errors=True)

    pico = pico_memoria_mib()
    print(f"\nPublicada {PUBLICADA.relative_to(ROOT)} · {PUBLICADA.stat().st_size / 2**20:.0f} MiB")
    print(f"Tiempo total {time.perf_counter() - inicio:.1f} s (referencias {t_referencias:.1f} s, "
          f"dbt build {t_build:.1f} s)" + (f" · pico de memoria del proceso dbt {pico:.0f} MiB" if pico else ""))
    print("Resultados:", estados)
    print("Nodos más lentos:", ", ".join(f"{n} {s:.1f} s" for s, n in lentos))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
