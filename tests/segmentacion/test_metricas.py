"""Casos sintéticos de control, independientes de los archivos crudos."""
import unittest
from decimal import Decimal as D

from chile_procurement.analysis.segmentacion.base import Order, reason
from chile_procurement.analysis.segmentacion.metricas import concentration, continuity, distribution, influence, summary


def sample(value, supplier="A", month=1):
    status = "incluida" if value is not None else "descuadre"
    return Order(month, "B", supplier, "AG", "CLP", status, value, {}, 0, False)


class MetricsTest(unittest.TestCase):
    def test_order_rules(self):
        self.assertEqual(reason(False, "99", "CLP", False, [D(98)], D(99)), "incluida")
        self.assertEqual(reason(False, "99", "CLP", False, [D("97.99")], D(99)), "descuadre")
        self.assertEqual(reason(False, "99", "CLP", False, [D(100), D(-1)], D(99)), "negativa")
        self.assertEqual(reason(False, "99", "CLP", False, [None], D(99)), "incompleta")
        self.assertEqual(reason(False, "99", "USD", False, [D(99)], D(99)), "otra moneda")

    def test_denominators(self):
        rows = [sample(D(3)), sample(D(1), "C"), sample(None, "C")]
        result = summary(rows)
        self.assertEqual(result["prov_clp_hhi"], 6250)
        self.assertAlmostEqual(result["prov_oc_hhi"], 10000*5/9)
        self.assertEqual(result["comp_clp_hhi"], 10000)
        self.assertEqual(result["cobertura_oc"], 2/3)
        for value, supplier in [(D(1), ""), (D(0), "A"), (None, "A")]:
            self.assertIsNone(summary([sample(value, supplier)])["prov_clp_hhi"])

    def test_influence(self):
        rows = [sample(D(3)), sample(D(1), "C"), sample(D(2))]
        brute = [concentration(rows[:i]+rows[i+1:], "supplier", True)["hhi"] for i in range(3)]
        for x, y in zip(influence(rows, "supplier"), (min(brute), max(brute))):
            self.assertAlmostEqual(x, y)

    def test_distribution_and_recurrence(self):
        self.assertEqual(distribution([D(1), D(5)])["ric"], 2)
        self.assertEqual(continuity([sample(None, month=m) for m in (1, 1, 2, 4)]), (3, 2))
