import sys
import unittest
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ons_carga.analytics import filter_period, summarize
from ons_carga.client import normalize_columns


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.data = normalize_columns(pd.DataFrame({
            "din_instante": ["2025-01-01", "2025-01-02", "2025-01-01"],
            "nom_subsistema": ["Sudeste/Centro-Oeste", "Sudeste/Centro-Oeste", "Sul"],
            "val_cargaenergiamwmed": [50000, 52000, 10000],
        }))

    def test_normalizes_ons_schema(self):
        self.assertEqual(list(self.data.columns), ["data", "subsistema", "carga_mwmed"])
        self.assertEqual(len(self.data), 3)

    def test_filter_and_summary(self):
        filtered = filter_period(self.data, ["Sudeste/Centro-Oeste"], date(2025, 1, 1), date(2025, 1, 2))
        stats = summarize(filtered)
        self.assertEqual(len(filtered), 2)
        self.assertEqual(stats["maximo"], 52000.0)
        self.assertEqual(stats["minimo"], 50000.0)
        self.assertEqual(stats["data_pico"], pd.Timestamp("2025-01-02"))

    def test_unrecognized_schema_fails_clearly(self):
        with self.assertRaisesRegex(Exception, "Não reconheci as colunas"):
            normalize_columns(pd.DataFrame({"foo": [1]}))


if __name__ == "__main__":
    unittest.main()
