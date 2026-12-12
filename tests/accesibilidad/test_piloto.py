"""Pruebas con datos sintéticos sin identificadores reales."""
import unittest
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

import pyarrow.parquet as pq

from chile_procurement.analysis.accesibilidad.base import alias, selection
from chile_procurement.analysis.accesibilidad.metricas import hhi, link, outcome, summary
from chile_procurement.ingestion.cotizaciones import BASE, EXTRA, convert, digest


class PilotTest(unittest.TestCase):
    def test_schema_and_integrity(self):
        with TemporaryDirectory() as tmp:
            for m, fields in [(9, BASE), (10, BASE+EXTRA)]:
                path = Path(tmp) / f"COT_2025-{m:02}.zip"
                with ZipFile(path, "w") as z:
                    for i, names in enumerate([fields, fields[::-1]]):
                        z.writestr(f"{i}.csv", ";".join(names)+"\n"+";".join(names)+"\n")
                with patch("chile_procurement.ingestion.cotizaciones.fetch", return_value={"sha256":digest(path)}):
                    self.assertEqual(convert(path), 2)
                    self.assertEqual(convert(path), 2)
                    data = pq.read_table(path.with_suffix(".parquet"))
                    self.assertEqual(data.column_names, fields)
                    self.assertEqual(data["Estado"].to_pylist(), ["Estado","Estado"])
            path = Path(tmp) / "COT_2025-11.zip"
            with ZipFile(path, "w") as z:
                z.writestr("invalido.csv", "Codigo;Estado\n")
            with patch("chile_procurement.ingestion.cotizaciones.fetch", return_value={"sha256":digest(path)}):
                with self.assertRaisesRegex(ValueError, "Esquema"):
                    convert(path)

    def test_alias(self):
        self.assertIsNotNone(alias(b"a", "1-9"))
        self.assertEqual(alias(b"a", "1-9"), alias(b"a", "19"))
        self.assertNotEqual(alias(b"a","19"), alias(b"b","19"))
        self.assertIsNone(alias(b"a", "NA"))

    def test_selection(self):
        self.assertEqual(selection({"a":{"si","no"}}, False)[0], "contradictoria")
        self.assertEqual(selection({"a":{"si"}, "b":{"si"}}, False)[0], "contradictoria")
        self.assertEqual(selection({"a":{"si"}}, True)[0], "no verificable")
        self.assertEqual(outcome(dict(seleccion="sin positiva", estado="Cerrada", referencias=0), False),
                         "pendiente")

    def test_denominators(self):
        a = dict(mes="2025-01", participantes=2, sin_id=0, seleccion="coherente", referencias=0,
                 localizada=False, confirmada=False, activa=False, neto=None, posterior=False)
        rows = [dict(a, solicitud="x"), dict(a, solicitud="y", sin_id=1)]
        data = summary(rows, {"x":{"a","b"}})
        self.assertEqual((data["solicitudes"],data["n"],data["participaciones"]), (2,1,2))
        self.assertEqual(data["confirmacion_sobre_coherentes"], 0)
        self.assertEqual(hhi([1,1]), 5000)

    def test_multiple_orders(self):
        t = defaultdict(list)
        t["solicitudes"].append(dict(solicitud="s", cierre="2025-12-31", unidad="u", organismo="o",
                                     elegida="a", codigos=1, referencias=2, seleccion="coherente"))
        t["productos"].append(dict(solicitud="s", producto="44103103"))
        for code in ("A","B"):
            t["referencias"].append(dict(solicitud="s", orden=code))
            t["ordenes"].append(dict(orden=code, enviada="2026-01-01", tipo="AG", proveedor="a",
                                      unidad="u", organismo="o", estado="Aceptada"))
            t["lineas_agrupadas"].append(dict(orden=code, producto="44103103", neto=20))
        result = link(t)
        self.assertEqual(len(result),1)
        self.assertTrue(all(r["coincide"] for r in t["enlaces"]))
        self.assertIsNone(result[0]["neto"])
