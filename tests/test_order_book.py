import unittest

from central.market_intelligence import analyze_order_book


class OrderBookTests(unittest.TestCase):
    def test_calculates_spread_and_bid_depth_imbalance(self):
        result = analyze_order_book({
            "bids": [["99.9", "10"], ["99.5", "5"]],
            "asks": [["100.1", "4"], ["100.5", "2"]],
        })
        self.assertAlmostEqual(result["spread_bps"], 20.0, places=2)
        self.assertGreater(result["depth_imbalance"], 0)
        self.assertEqual(result["depth_side_bias"], "maior profundidade compradora")
        self.assertIn("observed_at", result)
        self.assertEqual(result["observed_at_source"], "local_receipt_time")
        self.assertIn("best_ask - best_bid", result["spread_calculation"])
        self.assertIn("imbalance =", result["depth_calculation"])

    def test_rejects_crossed_book(self):
        with self.assertRaises(ValueError):
            analyze_order_book({"bids": [["101", "1"]], "asks": [["100", "1"]]})

    def test_rejects_non_finite_prices_and_quantities(self):
        for invalid in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    analyze_order_book({"bids": [[invalid, "1"]], "asks": [["100.1", "1"]]})
                with self.assertRaises(ValueError):
                    analyze_order_book({"bids": [["99.9", invalid]], "asks": [["100.1", "1"]]})

    def test_rejects_empty_book(self):
        with self.assertRaises(ValueError):
            analyze_order_book({"bids": [], "asks": []})


if __name__ == "__main__":
    unittest.main()
