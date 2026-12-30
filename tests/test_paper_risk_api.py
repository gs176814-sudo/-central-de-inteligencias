import unittest
from pydantic import ValidationError

from central.server import PaperRiskSizingInput, calculate_paper_risk_size


class PaperRiskApiTests(unittest.TestCase):
    def valid_payload(self):
        return {
            "equity": 1000, "risk_pct": 1, "entry_price": 100,
            "stop_price": 95, "target_price": 110, "fee_bps": 10,
            "slippage_bps": 5, "spread_bps": 0, "current_exposure": 0,
            "max_exposure_pct": 50, "daily_loss_used": 0,
            "max_daily_loss_pct": 3,
        }

    def test_requires_all_simulation_assumptions_explicitly(self):
        payload = self.valid_payload()
        del payload["equity"]
        with self.assertRaises(ValidationError):
            PaperRiskSizingInput(**payload)

    def test_spread_assumption_is_required(self):
        payload = self.valid_payload()
        del payload["spread_bps"]
        with self.assertRaises(ValidationError):
            PaperRiskSizingInput(**payload)

    def test_calculates_without_creating_a_trade_or_order(self):
        result = calculate_paper_risk_size(
            PaperRiskSizingInput(**self.valid_payload()), "test-ceo-session"
        )
        self.assertGreater(result["quantity"], 0)
        self.assertEqual(result["mode"], "simulation_only")
        self.assertEqual(result["quoted_spread_bps"], 0)
        self.assertEqual(result["order_execution"], "disabled")
        self.assertIn("Nenhuma posição foi registrada", result["note"])

    def test_daily_loss_lockout_returns_zero_quantity(self):
        payload = self.valid_payload()
        payload["daily_loss_used"] = 30
        result = calculate_paper_risk_size(
            PaperRiskSizingInput(**payload), "test-ceo-session"
        )
        self.assertEqual(result["quantity"], 0)
        self.assertFalse(result["within_limits"])


if __name__ == "__main__":
    unittest.main()
