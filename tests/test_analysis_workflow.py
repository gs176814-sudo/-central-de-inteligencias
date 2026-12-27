import unittest

from central.analysis_workflow import build_integrated_report


class IntegratedWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = {
            "symbol": "BTCUSDT", "market": "Binance Spot", "interval": "1h",
            "source": "Binance public market-data API",
            "observed_at": "2026-12-27T12:00:00+00:00",
            "price": 100.0, "bias": "altista",
            "indicators": {"sma20": 98.0, "sma50": 95.0, "rsi14": 62.0, "volume_vs_avg20": 1.7},
            "levels": {"support_20": 90.0, "resistance_20": 105.0},
        }

    def test_returns_seven_distinct_review_roles(self):
        report = build_integrated_report(self.snapshot)
        self.assertEqual(len(report["roles"]), 7)
        self.assertEqual(report["roles"][2]["agent"], "Analista Técnico")
        self.assertEqual(report["roles"][3]["agent"], "Volume e Liquidez")

    def test_does_not_claim_probability_or_enable_execution(self):
        decision = build_integrated_report(self.snapshot)["decision"]
        self.assertIsNone(decision["probability"])
        self.assertEqual(decision["order_execution"], "disabled")
        self.assertEqual(decision["stance"], "sem_sinal_operacional")

    def test_marks_missing_macro_and_order_book_data(self):
        report = build_integrated_report(self.snapshot)
        self.assertEqual(report["roles"][1]["status"], "dados insuficientes")
        self.assertEqual(report["roles"][3]["status"], "parcial")


if __name__ == "__main__":
    unittest.main()
