import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from central.bybit_spot import BybitDataError, fetch_spot_context, fetch_spot_ohlc


def ticker(symbol="BTCUSDT"):
    return {"list": [{
        "symbol": symbol, "lastPrice": "100", "bid1Price": "99.9", "ask1Price": "100.1",
        "volume24h": "1200", "turnover24h": "120000", "highPrice24h": "105",
        "lowPrice24h": "95", "price24hPcnt": "0.025",
    }]}


def book(symbol="BTCUSDT"):
    return {
        "s": symbol, "ts": "1798700000000", "cts": "1798700000000",
        "b": [["99.9", "10"], ["99.8", "20"]],
        "a": [["100.1", "12"], ["100.2", "18"]],
    }


class BybitSpotTests(unittest.TestCase):
    def test_context_parses_ticker_and_order_book_with_venue_provenance(self):
        with patch("central.bybit_spot._fetch_json", side_effect=[
            ticker(), book(),
        ]) as fetch:
            result = fetch_spot_context("BTCUSDT")
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["market"], "Bybit Spot")
        self.assertEqual(result["ticker_24h"]["price_change_24h_pct"], 2.5)
        self.assertEqual(result["ticker_24h"]["volume_24h_quote"], 120000)
        self.assertEqual(result["order_book"]["venue"], "bybit")
        self.assertGreater(result["order_book"]["bid_depth_quote_1pct"], 0)
        self.assertGreater(result["order_book"]["ask_depth_quote_1pct"], 0)
        self.assertEqual(fetch.call_count, 2)
        self.assertTrue(all(call.args[1]["category"] == "spot" for call in fetch.call_args_list))

    def test_context_returns_partial_when_one_feed_fails(self):
        with patch("central.bybit_spot._fetch_json", side_effect=[
            ticker(), BybitDataError("orderbook indisponível"),
        ]):
            result = fetch_spot_context("BTCUSDT")
        self.assertEqual(result["status"], "partial")
        self.assertIsNotNone(result["ticker_24h"])
        self.assertIsNone(result["order_book"])

    def test_context_rejects_crossed_order_book(self):
        crossed = book()
        crossed["b"] = [["100.2", "1"]]
        with patch("central.bybit_spot._fetch_json", side_effect=[ticker(), crossed]):
            result = fetch_spot_context("BTCUSDT")
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(result["order_book"])
        self.assertTrue(any("order_book" in item for item in result["limitations"]))

    def test_invalid_symbol_is_rejected_before_network(self):
        with patch("central.bybit_spot._fetch_json") as fetch:
            with self.assertRaises(ValueError):
                fetch_spot_context("BTC-USDT")
        fetch.assert_not_called()

    def test_ohlc_returns_only_closed_candles_and_preserves_base_quote_volume(self):
        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        current_start = now_ms // 300000 * 300000
        rows = [[current_start, "100", "102", "99", "101", "2", "202"],
                *[[current_start - i * 300000, "100", "102", "99", "101", "2", "202"]
                  for i in range(1, 61)]]
        with patch("central.bybit_spot._fetch_json", return_value={"list": rows}) as fetch:
            candles, meta = fetch_spot_ohlc("BTCUSDT", "5m", 60)
        self.assertEqual(len(candles), 60)
        self.assertEqual(candles[-1][5], "2.0")
        self.assertEqual(candles[-1][7], "202.0")
        self.assertEqual(meta["venue"], "bybit")
        self.assertEqual(meta["taker_buy_volume"], "unavailable_from_spot_kline")
        self.assertEqual(fetch.call_args.args[1]["category"], "spot")
        self.assertEqual(fetch.call_args.args[1]["limit"], 60)

    def test_ohlc_rejects_unsupported_interval_before_network(self):
        with patch("central.bybit_spot._fetch_json") as fetch:
            with self.assertRaises(ValueError):
                fetch_spot_ohlc("BTCUSDT", "2m", 60)
        fetch.assert_not_called()

    def test_ohlc_rejects_insufficient_closed_history(self):
        with patch("central.bybit_spot._fetch_json", return_value={"list": []}):
            with self.assertRaises(BybitDataError):
                fetch_spot_ohlc("BTCUSDT", "5m", 60)


if __name__ == "__main__":
    unittest.main()
