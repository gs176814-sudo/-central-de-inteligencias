import unittest

from central.market_intelligence import analyze_klines, validate_request


def make_candles(closes):
    rows = []
    for index, close in enumerate(closes):
        timestamp = 1_700_000_000_000 + index * 3_600_000
        rows.append([
            timestamp, str(close - 0.2), str(close + 0.5),
            str(close - 0.5), str(close), "10",
            timestamp + 3_599_999, "100", 1, "5", "50", "0",
        ])
    return rows


class MarketIntelligenceTests(unittest.TestCase):
    def test_validate_request_normalizes_symbol(self):
        self.assertEqual(validate_request(" btcusdt ", "1h", 100),
                         ("BTCUSDT", "1h", 100))

    def test_rejects_invalid_interval_and_limit(self):
        with self.assertRaises(ValueError):
            validate_request("BTCUSDT", "10m", 100)
        with self.assertRaises(ValueError):
            validate_request("BTCUSDT", "1h", 20)

    def test_analysis_returns_traceable_read_only_result(self):
        closes = [100.0]
        changes = [1.0, 1.0, 1.0, -1.0, -1.0]
        for index in range(59):
            closes.append(closes[-1] + changes[index % len(changes)])
        result = analyze_klines("BTCUSDT", "1h", make_candles(closes))
        self.assertEqual(result["bias"], "altista")
        self.assertEqual(result["market"], "Binance Spot")
        self.assertEqual(result["source"], "Binance public market-data API")
        self.assertGreater(result["indicators"]["sma20"], result["indicators"]["sma50"])
        self.assertIn("limitations", result)
        self.assertNotIn("order", result)

    def test_rejects_insufficient_candles(self):
        with self.assertRaises(ValueError):
            analyze_klines("BTCUSDT", "1h", make_candles([100] * 20))


if __name__ == "__main__":
    unittest.main()
