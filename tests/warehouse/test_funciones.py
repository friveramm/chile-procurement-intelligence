"""Comprueba que las funciones escalares de DuckDB creadas por dbt replican las de los pilotos Python."""
import re
import unittest
from decimal import Decimal
from pathlib import Path

from chile_procurement.analysis.eda_ordenes_de_compra_2025 import normalize
from chile_procurement.analysis.segmentacion.base import channel, number

try:
    import duckdb
except ImportError:
    duckdb = None

MACROS = Path(__file__).resolve().parents[2] / "dbt/macros/funciones_duckdb.sql"


def sql_funciones():
    """Extrae el cuerpo SQL de la macro de dbt crear_funciones(), que no contiene Jinja."""
    texto = MACROS.read_text(encoding="utf-8")
    cuerpo = re.search(r"{% macro crear_funciones\(\) %}(.*?){% endmacro %}", texto, re.S).group(1)
    if "{{" in cuerpo or "{%" in cuerpo:
        raise ValueError("crear_funciones() debe ser SQL sin Jinja para poder probarse aquí")
    return cuerpo


@unittest.skipIf(duckdb is None, "Requiere el entorno .venv-dbt")
class FuncionesEquivalentes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.con = duckdb.connect()
        cls.con.execute(sql_funciones())

    def valor(self, sql, *params):
        return self.con.execute(sql, list(params)).fetchall()[0][0]

    def test_normalizar_y_codigo(self):
        for raw in ["", "  ", "NA", " n/a ", "Null", "0", "-1", "nan", " 12  34 ", "\t7\n", "ABC"]:
            self.assertEqual(self.valor("SELECT normalizar(?)", raw), normalize(raw), repr(raw))
            self.assertEqual(self.valor("SELECT codigo(?)", raw), normalize(raw) or None, repr(raw))

    def test_decimal_publicado(self):
        for raw in ["1", "1,5", "-0,25", "6e+05", "1,5E+03", "123,4567890123456", "NA", "", "NaN",
                    "Infinity", "0,0000000000001", "999999999999,9999999999999"]:
            duck = self.valor("SELECT decimal_publicado(?)::VARCHAR", raw)
            self.assertEqual(None if duck is None else Decimal(duck), number(raw), repr(raw))

    def test_canal(self):
        casos = [("AG", ""), ("CM", "Proveniente de convenio marco"), ("SE", "Proveniente de licitación pública"),
                 ("SE", "Proveniente de licitación privada"), ("SE", "Proveniente de convenio marco"),
                 ("SE", "Otra procedencia"), ("TD", "Proveniente de licitación pública")]
        for tipo, procedencia in casos:
            self.assertEqual(self.valor("SELECT canal_oc(?, ?)", tipo, procedencia), channel(tipo, procedencia))


if __name__ == "__main__":
    unittest.main()
