import unittest
from unittest.mock import patch

from central.macro_intelligence import fetch_sgs_series, fetch_brazil_macro_snapshot, MacroDataError


class MacroIntelligenceTests(unittest.TestCase):
    @patch("central.macro_intelligence.urlopen")
    def test_fetch_sgs_series_parses_official_values(self, mocked):
        class Response:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return b'[{"data":"20/12/2026","valor":"15.00"},{"data":"21/12/2026","valor":"15.00"}]'
        mocked.return_value = Response()
        result = fetch_sgs_series(432)
        self.assertEqual(result[-1]["value"], 15.0)

    @patch("central.macro_intelligence.urlopen")
    def test_rejects_future_sgs_observation(self, mocked):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return b'[{"data":"31/12/2099","valor":"15.00"},{"data":"01/01/2100","valor":"15.00"}]'
        mocked.return_value = Response()
        with self.assertRaisesRegex(MacroDataError, "observação futura"):
            fetch_sgs_series(432)

    def test_rejects_unknown_series(self):
        with self.assertRaises(ValueError):
            fetch_sgs_series(99999)

    @patch("central.macro_intelligence.urlopen")
    def test_fetches_official_ibc_br_series(self, mocked):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self):
                return b'[{"data":"01/10/2026","valor":"150.1"},{"data":"01/11/2026","valor":"151.2"}]'
        mocked.return_value = Response()
        result = fetch_sgs_series(24363)
        self.assertEqual(result[-1]["value"], 151.2)

    @patch("central.macro_intelligence.fetch_sgs_series")
    def test_macro_snapshot_keeps_partial_data(self, mocked):
        mocked.side_effect = [
            [{"date":"20/12/2026","value":15.0},{"date":"21/12/2026","value":15.0}],
            MacroDataError("offline"),
            [{"date":"01/10/2026","value":150.1},{"date":"01/11/2026","value":151.2}],
        ]
        result = fetch_brazil_macro_snapshot()
        self.assertEqual(result["indicators"]["selic_meta"]["status"], "available")
        self.assertEqual(result["indicators"]["usd_brl"]["status"], "unavailable")
        self.assertIn("usd_brl", result["errors"])
        self.assertEqual(result["indicators"]["ibc_br"]["status"], "available")
        self.assertGreaterEqual(result["indicators"]["selic_meta"]["data_age_days"], 8)
        self.assertEqual(result["indicators"]["selic_meta"]["freshness"], "stale")
        self.assertEqual(result["indicators"]["ibc_br"]["freshness"], "fresh")


if __name__ == "__main__":
    unittest.main()
