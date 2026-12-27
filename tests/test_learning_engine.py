import unittest

from central.learning_engine import create_observation, resolve_observation, summarize_observations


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


if __name__ == "__main__":
    unittest.main()
