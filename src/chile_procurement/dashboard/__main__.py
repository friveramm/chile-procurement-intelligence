"""Sirve el dashboard local en http://127.0.0.1:8765."""
import argparse
import json
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from chile_procurement.dashboard.consultas import conectar, consultar, opciones

ESTATICOS = Path(__file__).with_name("static")
RUTAS = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"), "/style.css": ("style.css", "text/css")}


def serializar(valor):
    if isinstance(valor, Decimal):
        return str(valor)
    return valor.isoformat()


class Dashboard(BaseHTTPRequestHandler):
    def responder(self, cuerpo, tipo, estado=200):
        self.send_response(estado)
        self.send_header("Content-Type", f"{tipo}; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(cuerpo)

    def json(self, datos, estado=200):
        self.responder(json.dumps(datos, default=serializar, ensure_ascii=False).encode(), "application/json", estado)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path in RUTAS:
            archivo, tipo = RUTAS[url.path]
            self.responder((ESTATICOS / archivo).read_bytes(), tipo)
        elif url.path in ("/api/opciones", "/api/demanda"):
            try:
                filtros = {k: v[0] for k, v in parse_qs(url.query).items()}
                with conectar() as conexion:
                    datos = opciones(conexion) if url.path == "/api/opciones" else consultar(conexion, filtros)
                self.json(datos)
            except ValueError as error:
                self.json({"error": str(error)}, 400)
            except Exception:
                self.log_error("No se pudo consultar la base analítica")
                self.json({"error": "No se pudo consultar DuckDB. Verifica que la base TI esté construida y disponible."}, 503)
        else:
            self.send_error(404)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--puerto", type=int, default=8765)
    args = parser.parse_args()
    with conectar() as conexion:
        conexion.execute("SELECT 1 FROM marts.detalle_tipo_ti LIMIT 1")
        conexion.execute("SELECT 1 FROM marts.detalle_lineas_ti LIMIT 1")
    with ThreadingHTTPServer(("127.0.0.1", args.puerto), Dashboard) as servidor:
        print(f"Dashboard disponible en http://127.0.0.1:{args.puerto}", flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
