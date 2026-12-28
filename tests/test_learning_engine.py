import unittest

from central.learning_engine import create_observation, resolve_observation, summarize_observations, summarize_forecast_feedback


class LearningEngineTests(unittest.TestCase):
    def observation(self, **changes):
        data = {
            "symbol": "BTCUSDT", "interval": "1h", "expected_direction": "up",
            "entry_price": 100, "thesis": "Preço acima das médias com volume crescente.",
            "invalidation": "Fechamento abaixo do suporte observado.",
            "confidence": "medium",
        }
        data.update(changes)
        return create_observation(data)

    def test_create_valid_observation(self):
        item = self.observation()
        self.assertEqual(item["status"], "open")
        self.assertEqual(item["kind"], "learning_observation")

    def test_rejects_invalid_observation(self):
        with self.assertRaises(ValueError):
            self.observation(entry_price=0)
        with self.assertRaises(ValueError):
            self.observation(expected_direction="buy")

    def test_rejects_non_finite_reference_prices(self):
        for price in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(price=price):
                with self.assertRaises(ValueError):
                    self.observation(entry_price=price)

    def test_rejects_non_finite_realized_prices(self):
        item = self.observation()
        for price in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(price=price):
                with self.assertRaises(ValueError):
                    resolve_observation(item, price)

    def test_resolves_directional_outcome(self):
        item = resolve_observation(self.observation(), 105)
        self.assertEqual(item["outcome"], "correct")
        self.assertAlmostEqual(item["realized_return_pct"], 5.0)

    def test_equal_price_is_neutral_not_incorrect(self):
        item = resolve_observation(self.observation(), 100)
        self.assertEqual(item["outcome"], "neutral")
        summary = summarize_observations([item])
        self.assertEqual(summary["resolved"], 1)
        self.assertEqual(summary["neutral"], 1)
        self.assertEqual(summary["directional_resolved"], 0)
        self.assertIsNone(summary["directional_accuracy_pct"])

    def test_neutral_observations_do_not_distort_directional_accuracy(self):
        correct = resolve_observation(self.observation(), 105)
        neutral = resolve_observation(self.observation(), 100)
        summary = summarize_observations([correct, neutral])
        self.assertEqual(summary["resolved"], 2)
        self.assertEqual(summary["directional_resolved"], 1)
        self.assertEqual(summary["correct"], 1)
        self.assertEqual(summary["incorrect"], 0)
        self.assertEqual(summary["directional_accuracy_pct"], 100.0)

    def test_resolved_observation_cannot_be_resolved_twice(self):
        item = resolve_observation(self.observation(), 105)
        with self.assertRaises(ValueError):
            resolve_observation(item, 106)

    def test_summary_warns_about_small_sample(self):
        items = [resolve_observation(self.observation(), 105)]
        summary = summarize_observations(items)
        self.assertEqual(summary["directional_accuracy_pct"], 100.0)
        self.assertEqual(summary["sample_quality"], "insufficient")
        self.assertEqual(summary["resolved"], 1)


    def test_forecast_feedback_is_grouped_by_horizon_and_source(self):
        forecasts = []
        for index in range(35):
            forecasts.append({
                "kind": "market_forecast", "symbol": "BTCUSDT", "interval": "1h",
                "source": "Binance Spot public candles",
                "created_at": f"2026-12-28T00:{index:02d}:00+00:00",
                "reference_price": 100.0, "decision": {"direction": "long"},
                "evaluation": {
                    "1h": {"status": "evaluated", "direction_correct": index < 20,
                           "directional_return_pct": 1.0 if index < 20 else -1.0,
                           "observed_price": 101.0 if index < 20 else 99.0},
                    "4h": {"status": "evaluated", "direction_correct": index < 8,
                           "directional_return_pct": 0.5 if index < 8 else -0.5},
                },
            })
        forecasts.append({
            "kind": "market_forecast", "symbol": "BTCUSDT", "interval": "1h",
            "source": "MetaTrader5 local bridge",
            "evaluation": {"1h": {"status": "evaluated", "direction_correct": True,
                                  "directional_return_pct": 1.0}},
        })
        summary = summarize_forecast_feedback(
            forecasts, "BTCUSDT", "1h", "Binance Spot public candles"
        )
        self.assertEqual(summary["status"], "available")
        self.assertEqual(summary["forecast_count"], 35)
        self.assertEqual(summary["by_horizon"]["1h"]["evaluated"], 35)
        self.assertAlmostEqual(summary["by_horizon"]["1h"]["directional_accuracy_pct"], 57.14)
        self.assertEqual(summary["by_horizon"]["1h"]["sample_quality"], "descriptive_only")
        self.assertEqual(summary["by_horizon"]["4h"]["evaluated"], 35)
        self.assertTrue(all(x["source"] == "Binance Spot public candles" for x in summary["recent_examples"]))

    def test_forecast_feedback_marks_small_samples_insufficient(self):
        summary = summarize_forecast_feedback([{
            "kind": "market_forecast", "symbol": "EURUSD", "interval": "1h",
            "source": "MetaTrader5 local bridge",
            "evaluation": {"1h": {"status": "evaluated", "direction_correct": True,
                                  "directional_return_pct": 0.2}},
        }], "EURUSD", "1h", "MetaTrader5 local bridge")
        self.assertEqual(summary["by_horizon"]["1h"]["evaluated"], 1)
        self.assertEqual(summary["by_horizon"]["1h"]["sample_quality"], "insufficient")
        self.assertIn("probabilidade", summary["warning"])

    def test_trade_feedback_uses_only_matching_closed_symbol_and_interval(self):
        from central.learning_engine import summarize_trade_feedback

        trades = [
            {"kind":"paper_trade","status":"closed","symbol":"BTCUSDT","interval":"1h",
             "net_pnl":12.0,"return_pct":1.2,"r_multiple":1.5,"exit_reason":"take_profit",
             "thesis":"Confirmação de tendência após fechamento acima da média.",
             "invalidation":"Fechamento abaixo do suporte.","closed_at":"2026-12-01T00:00:00Z"},
            {"kind":"paper_trade","status":"closed","symbol":"BTCUSDT","interval":"1h",
             "net_pnl":-5.0,"return_pct":-0.5,"r_multiple":-0.7,"exit_reason":"stop_loss",
             "thesis":"Continuação da tendência.","invalidation":"Perda do suporte.",
             "closed_at":"2026-12-02T00:00:00Z"},
            {"kind":"paper_trade","status":"open","symbol":"BTCUSDT","interval":"1h","net_pnl":0},
            {"kind":"paper_trade","status":"closed","symbol":"ETHUSDT","interval":"1h","net_pnl":50},
            {"kind":"paper_trade","status":"closed","symbol":"BTCUSDT","interval":"4h","net_pnl":50},
        ]
        result = summarize_trade_feedback(trades, "BTCUSDT", "1h")
        self.assertEqual(result["sample_size"], 2)
        self.assertEqual(result["wins"], 1)
        self.assertEqual(result["losses"], 1)
        self.assertEqual(result["net_pnl_total"], 7.0)
        self.assertEqual(result["sample_quality"], "insufficient")
        self.assertEqual(len(result["recent_examples"]), 2)

    def test_trade_feedback_empty_sample_is_explicit(self):
        from central.learning_engine import summarize_trade_feedback
        result = summarize_trade_feedback([], "BTCUSDT", "1h")
        self.assertEqual(result["status"], "no_matching_closed_paper_trades")
        self.assertIsNone(result["win_rate_pct"])


if __name__ == "__main__":
    unittest.main()
