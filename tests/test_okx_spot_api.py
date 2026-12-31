import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from central.okx_spot import OkxDataError, fetch_spot_context, fetch_spot_ohlc
from central.server import app

TOKEN = "okx-api-test-token-long-enough-123456"


class OkxSpotAdapterTests(unittest.TestCase):
    def test_context_parses_public_ticker_and_order_book(self):
        ticker = [{
            "instId": "BTC-USDT", "last": "100", "bidPx": "99.9", "askPx": "100.1",
            "bidSz": "2", "askSz": "3", "open24h": "98", "high24h": "102",
            "low24h": "97", "vol24h": "1000", "volCcy24h": "100000",
            "ts": "1798747200000",
        }]
        book = [{
            "bids": [["99.9", "2", "0", "3"], ["99.5", "4", "0", "2"]],
            "asks": [["100.1", "3", "0", "2"], ["100.5", "5", "0", "1"]],
            "ts": "1798747200000", "seqId": 12,
        }]
        with patch("central.okx_spot._fetch_json", side_effect=[ticker, book]) as fetch:
            result = fetch_spot_context("BTC-USDT")
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["venue"], "okx")
        self.assertEqual(result["ticker_24h"]["volume_24h_base"], 1000.0)
        self.assertEqual(result["order_book"]["best_bid"], 99.9)
        self.assertGreater(result["order_book"]["bid_depth_quote_1pct"], 0)
        self.assertEqual(result["order_book"]["depth_imbalance"], result["order_book"]["depth_imbalance_1pct"])
        self.assertEqual(result["order_book"]["source"], "OKX Spot public order book")
        self.assertEqual(fetch.call_count, 2)

    def test_context_returns_partial_when_one_public_feed_fails(self):
        ticker = [{
            "instId": "BTC-USDT", "last": "100", "bidPx": "99.9", "askPx": "100.1",
            "bidSz": "2", "askSz": "3", "open24h": "98", "high24h": "102",
            "low24h": "97", "vol24h": "1000", "volCcy24h": "100000",
            "ts": "1798747200000",
        }]
        with patch("central.okx_spot._fetch_json", side_effect=[ticker, OkxDataError("book unavailable")]):
            result = fetch_spot_context("BTC-USDT")
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["data_quality"]["ticker_24h"], "available")
        self.assertEqual(result["data_quality"]["order_book"], "unavailable")

    def test_ohlc_uses_only_confirmed_closed_candles_and_paginates(self):
        def row(ts, confirm="1"):
            return [str(ts), "100", "101", "99", "100.5", "12", "1200", "1200", confirm]
        first = [row(1798747200000 - i * 3_600_000) for i in range(300)]
        second = [row(1798747200000 - (300 + i) * 3_600_000) for i in range(50)]
        first.append(row(1798747200000 + 3_600_000, "0"))
        with patch("central.okx_spot._fetch_json", side_effect=[first, second]) as fetch:
            candles, meta = fetch_spot_ohlc("BTC-USDT", "1h", 350)
        self.assertEqual(len(candles), 350)
        self.assertEqual(candles, sorted(candles, key=lambda x: x[0]))
        self.assertEqual(meta["venue"], "okx")
        self.assertEqual(meta["taker_buy_volume"], "unavailable_from_public_OHLC")
        self.assertEqual(candles[-1][7], "1200.0")
        self.assertEqual(meta["latest_closed_candle_volume_quote"], 1200.0)
        self.assertEqual(meta["pages_fetched"], 2)
        self.assertEqual(fetch.call_count, 2)
        self.assertNotIn(1798747200000 + 3_600_000, [x[0] for x in candles])

    def test_ohlc_rejects_unsupported_bar_and_bad_instrument(self):
        with self.assertRaises(ValueError):
            fetch_spot_ohlc("BTC-USDT", "2m", 60)
        with self.assertRaises(ValueError):
            fetch_spot_ohlc("BTCUSDT", "1h", 60)

    def test_context_rejects_crossed_order_book(self):
        ticker = [{
            "instId": "BTC-USDT", "last": "100", "bidPx": "99.9", "askPx": "100.1",
            "bidSz": "2", "askSz": "3", "open24h": "98", "high24h": "102",
            "low24h": "97", "vol24h": "1000", "volCcy24h": "100000",
            "ts": "1798747200000",
        }]
        book = [{"bids": [["101", "2", "0", "1"]], "asks": [["100", "3", "0", "1"]], "ts": "1798747200000"}]
        with patch("central.okx_spot._fetch_json", side_effect=[ticker, book]):
            result = fetch_spot_context("BTC-USDT")
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(result["order_book"])


class OkxSpotApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "CENTRAL_API_TOKEN": TOKEN,
            "CENTRAL_DATABASE_PATH": str(Path(self.temp.name) / "okx-api.sqlite3"),
        }, clear=True)
        self.env.start()
        self.client = TestClient(app, base_url="https://example.test")
        self.headers = {"Authorization": "Bearer " + TOKEN}

    def tearDown(self):
        self.client.close()
        self.env.stop()
        self.temp.cleanup()

    @patch("central.server.fetch_okx_spot_context", return_value={
        "status": "available", "venue": "okx", "market": "OKX Spot",
        "symbol": "BTC-USDT", "ticker_24h": {"last_price": 100.0},
        "order_book": {"spread_bps": 2.0}, "execution": "disabled",
    })
    def test_authenticated_route_returns_public_context_only(self, fetch):
        response = self.client.get("/api/market/okx?inst_id=BTC-USDT", headers=self.headers)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["venue"], "okx")
        self.assertEqual(response.json()["execution"], "disabled")
        fetch.assert_called_once_with("BTC-USDT")

    def test_route_requires_ceo_authentication(self):
        response = self.client.get("/api/market/okx?inst_id=BTC-USDT")
        self.assertEqual(response.status_code, 401)

    def test_invalid_instrument_maps_to_422_without_network(self):
        response = self.client.get("/api/market/okx?inst_id=BTCUSDT", headers=self.headers)
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
