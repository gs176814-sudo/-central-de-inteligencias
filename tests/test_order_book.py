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
        self.assertIn("spread_pct", result)
        self.assertLessEqual(result["bid_depth_quote_0_1pct"], result["bid_depth_quote_0_5pct"])
        self.assertLessEqual(result["bid_depth_quote_0_5pct"], result["bid_depth_quote_1pct"])
        self.assertLessEqual(result["ask_depth_quote_0_1pct"], result["ask_depth_quote_0_5pct"])
        self.assertLessEqual(result["ask_depth_quote_0_5pct"], result["ask_depth_quote_1pct"])
        self.assertIn("best_ask - best_bid", result["spread_calculation"])
        self.assertIn("imbalance =", result["depth_calculation"])


    def test_reports_snapshot_metadata_and_top_of_book_microprice(self):
        result = analyze_order_book({
            "lastUpdateId": 98765, "requested_limit": 100,
            "bids": [["99.9", "10"], ["99.5", "5"]],
            "asks": [["100.1", "4"], ["100.5", "2"]],
        })
        self.assertEqual(result["snapshot_id"], 98765)
        self.assertEqual(result["requested_limit"], 100)
        self.assertEqual(result["bid_levels_received"], 2)
        self.assertEqual(result["ask_levels_received"], 2)
        self.assertAlmostEqual(result["microprice"], (100.1 * 10 + 99.9 * 4) / 14)
        self.assertIn("microprice_deviation_bps", result)
        self.assertTrue(any("não representa necessariamente todo o livro" in item for item in result["limitations"]))

    def test_rejects_unsorted_or_duplicate_book_levels(self):
        invalid_books = [
            {"bids": [["99.5", "1"], ["99.9", "1"]], "asks": [["100.1", "1"]]},
            {"bids": [["99.9", "1"], ["99.9", "2"]], "asks": [["100.1", "1"]]},
            {"bids": [["99.9", "1"]], "asks": [["100.5", "1"], ["100.1", "1"]]},
            {"bids": [["99.9", "1"]], "asks": [["100.1", "1"], ["100.1", "2"]]},
        ]
        for book in invalid_books:
            with self.subTest(book=book):
                with self.assertRaisesRegex(ValueError, "ordem|duplicados"):
                    analyze_order_book(book)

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
