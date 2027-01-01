import unittest
from datetime import datetime, timezone

from central.binance_futures import FuturesDataError, _parse_futures_klines


class FuturesTechnicalContextTests(unittest.TestCase):
    def _candles(self, count=100):
        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        start = now_ms - (count + 2) * 15 * 60 * 1000
        rows = []
        for index in range(count):
            open_time = start + index * 15 * 60 * 1000
            close = 100.0 + index * 0.1
            rows.append([
                open_time, str(close - 0.05), str(close + 0.2),
                str(close - 0.2), str(close), "10",
                open_time + 15 * 60 * 1000 - 1, "1000", 120,
                "6", "600", "0"
            ])
        return rows

    def test_closed_futures_candles_return_indicators_and_flow(self):
        result = _parse_futures_klines(self._candles(), "BTCUSDT", "15m")
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["symbol"], "BTCUSDT")
        self.assertEqual(result["interval"], "15m")
        self.assertAlmostEqual(result["sma20"], 109.05)
        self.assertAlmostEqual(result["sma50"], 107.55)
        self.assertAlmostEqual(result["volume_vs_avg20"], 1.0)
        self.assertAlmostEqual(result["taker_buy_ratio"], 0.6)
        self.assertEqual(result["bias"], "altista")
        self.assertIsNotNone(result["rsi14"])
        self.assertIsNotNone(result["atr14"])

    def test_rejects_insufficient_futures_candle_history(self):
        with self.assertRaises(FuturesDataError):
            _parse_futures_klines(self._candles(20), "BTCUSDT", "15m")


if __name__ == "__main__":
    unittest.main()
