"""Pruebas de las expresiones semánticas sobre ejemplos sintéticos."""
import unittest
from pathlib import Path

try:
    import duckdb
    from jinja2 import Environment
except ImportError:
    duckdb = None


@unittest.skipIf(duckdb is None, "Requiere el entorno .venv-dbt")
class TestNaturaleza(unittest.TestCase):
    def test_senales_semanticas(self):
        macro = Path(__file__).resolve().parents[2] / "dbt/macros/naturaleza_ti.sql"
        funciones = Environment().from_string(macro.read_text(encoding="utf-8")).module
        senales = funciones.senales_naturaleza('texto')
        categoria = funciones.categoria_naturaleza('s')
        casos = [
            ("Renovación suministro arriendo y otros impresoras por 12 meses", "Arriendo", True),
            ("SERVICIO ARRIENDO DE 44 IMPRESORAS. COSTO VARIABLE MENSUAL 152429 COPIAS", "Arriendo", False),
            ("Servicio arriendo impresoras", "Arriendo", False),
            ("Servicio de arriendo suministro y mantención de impresoras", "Arriendo", False),
            ("Compra de 10 impresoras", "Compra de bienes", False),
            ("Servicio de impresión administrada", "Servicios", False),
            ("Servicio de Salud", "Sin evidencia suficiente", False),
            ("Orden de compra ágil", "Sin evidencia suficiente", False),
            ("Renovación de licencias Microsoft", "Licencia o suscripción", True),
            ("Compra de equipos y arriendo de impresoras", "Mixta o ambigua", False),
            ("Sin arriendo de impresoras", "Mixta o ambigua", False),
            ("Consumibles para impresoras en arriendo", "Sin evidencia suficiente", False),
            ("", "Sin evidencia suficiente", False),
        ]
        with duckdb.connect() as con:
            for texto, esperado, renovacion in casos:
                with self.subTest(texto=texto):
                    resultado = con.execute(f"""
                        WITH x AS (SELECT lower(strip_accents(?)) AS texto),
                        y AS (SELECT {senales} AS s FROM x)
                        SELECT {categoria}, s.renovacion FROM y
                    """, [texto]).fetchone()
                    self.assertEqual(resultado, (esperado, renovacion))
