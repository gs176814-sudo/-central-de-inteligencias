import unittest

from central.risk_engine import calculate_long_spot_size


class QuantitativeRiskTests(unittest.TestCase):
    def valid_input(self):
        return {
            "equity": 1000, "risk_pct": 1, "entry_price": 100,
            "stop_price": 95, "target_price": 110,
            "fee_bps": 10, "slippage_bps": 5, "spread_bps": 0,
            "current_exposure": 0, "max_exposure_pct": 50,
            "daily_loss_used": 0, "max_daily_loss_pct": 3,
        }

    def test_sizes_position_under_risk_and_exposure_caps(self):
        result = calculate_long_spot_size(self.valid_input())
        self.assertGreater(result["quantity"], 0)
        self.assertLessEqual(result["estimated_loss_at_stop"], 10)
        self.assertLessEqual(result["estimated_notional"], 500)
        self.assertTrue(result["within_limits"])
        self.assertTrue(result["net_reward_positive"])
        self.assertEqual(result["order_execution"], "disabled")

    def test_daily_loss_limit_blocks_new_risk(self):
        data = self.valid_input()
        data["daily_loss_used"] = 30
        result = calculate_long_spot_size(data)
        self.assertEqual(result["quantity"], 0)
        self.assertEqual(result["limiting_factor"], "daily_loss_limit")

    def test_existing_exposure_limits_size(self):
        data = self.valid_input()
        data["current_exposure"] = 490
        result = calculate_long_spot_size(data)
        self.assertLessEqual(result["estimated_notional"], 10)

    def test_quoted_spread_reduces_quantity_and_net_reward(self):
        baseline = calculate_long_spot_size(self.valid_input())
        data = self.valid_input()
        data["spread_bps"] = 20
        with_spread = calculate_long_spot_size(data)
        self.assertEqual(with_spread["quoted_spread_bps"], 20)
        self.assertLess(with_spread["quantity"], baseline["quantity"])
        self.assertLess(
            with_spread["net_reward_per_unit_including_costs"],
            baseline["net_reward_per_unit_including_costs"],
        )

    def test_non_positive_net_reward_after_costs_blocks_sizing(self):
        data = self.valid_input()
        data["target_price"] = 100.05
        result = calculate_long_spot_size(data)
        self.assertLessEqual(result["net_reward_per_unit_including_costs"], 0)
        self.assertFalse(result["net_reward_positive"])
        self.assertEqual(result["quantity"], 0)
        self.assertIsNone(result["risk_reward_net"])
        self.assertEqual(result["limiting_factor"], "non_positive_net_reward")
        self.assertFalse(result["within_limits"])

    def test_rejects_wrong_long_price_order(self):
        data = self.valid_input()
        data["stop_price"] = 101
        with self.assertRaises(ValueError):
            calculate_long_spot_size(data)

    def test_rejects_non_finite_inputs(self):
        data = self.valid_input()
        data["equity"] = float("nan")
        with self.assertRaises(ValueError):
            calculate_long_spot_size(data)


if __name__ == "__main__":
    unittest.main()
