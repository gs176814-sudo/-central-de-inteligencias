import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from central.coinboss_futures import (
    CoinBossDataError,
    _summarize,
    fetch_coinboss_technical_context,
)


class CoinBossFuturesTests(unittest.TestCase):
    def _payload(self, interval="1h", count=100):
        duration_ms = {"1h": 3600000, "4h": 14400000, "1d": 86400000}[interval]
        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        start = now_ms - (count + 1) * duration_ms
        rows = []
        for index in range(count):
            close = 100 + index * 0.25
            rows.append({
                "t": start + index * duration_ms,
                "o": close - 0.1,
                "h": close + 0.2,
                "l": close - 0.2,
                "c": close,
                "vol": 12 + (index % 3),
            })
        return {"success": True, "coin": "BTC", "interval": interval, "now": now_ms, "data": rows}

    def test_summary_uses_closed_candles_and_reports_missing_taker_flow(self):
        result = _summarize(self._payload(), "BTC", "1h")
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["source"], "CoinBoss public derivatives candles")
        self.assertEqual(result["source_venue"], "not_exposed_per_candle")
        self.assertIsNone(result["taker_buy_ratio"])
        self.assertIsNotNone(result["sma20"])
        self.assertIsNotNone(result["sma50"])
        self.assertIsNotNone(result["rsi14"])
        self.assertIsNotNone(result["atr14"])
        self.assertIsNotNone(result["volume_vs_avg20"])
        self.assertLess(result["support_20"], result["resistance_20"])

    def test_invalid_ohlc_is_rejected(self):
        payload = self._payload()
        payload["data"][-1]["h"] = payload["data"][-1]["l"] - 1
        with self.assertRaises(CoinBossDataError):
            _summarize(payload, "BTC", "1h")

    def test_no_closed_history_is_rejected(self):
        payload = self._payload(count=20)
        with self.assertRaises(CoinBossDataError):
            _summarize(payload, "BTC", "1h")

    @patch("central.coinboss_futures._fetch_json")
    def test_fetch_returns_explicit_coinboss_provider_and_timeframes(self, mocked):
        mocked.side_effect=lambda coin, interval, limit: self._payload(interval)
        result = fetch_coinboss_technical_context("BTCUSDT")
        self.assertEqual(result["provider"], "CoinBoss")
        self.assertEqual(result["status"], "available")
        self.assertEqual(set(result["timeframes"]), {"1h", "4h", "1d"})
        self.assertEqual(result["venue_attribution"], "not_exposed_per_candle")
        self.assertEqual(result["execution"], "disabled")

    def test_15m_is_not_silently_supported(self):
        with self.assertRaises(ValueError):
            fetch_coinboss_technical_context("BTCUSDT", ("15m",))

    def test_invalid_symbol_is_rejected_before_network(self):
        with patch("central.coinboss_futures._fetch_json") as mocked:
            with self.assertRaises(ValueError):
                fetch_coinboss_technical_context("BTC/USDT")
            mocked.assert_not_called()


if __name__ == "__main__":
    unittest.main()
