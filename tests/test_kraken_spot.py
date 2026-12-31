"""Tests for the read-only Kraken Spot adapter."""
import unittest
from unittest.mock import patch
from urllib.error import URLError

from central.kraken_spot import KrakenDataError, fetch_spot_ohlc, fetch_spot_context
from central.market_intelligence import analyze_klines


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self):
        import json
        return json.dumps(self.payload).encode()


def ticker_payload():
    return {"error": [], "result": {"XXBTZUSD": {
        "a": ["100.2", "1", "1.0"], "b": ["100.1", "1", "1.0"],
        "c": ["100.15", "0.01"], "v": ["100", "250"],
        "p": ["99.9", "100.0"], "t": [1000, 2400],
        "l": ["90", "95"], "h": ["110", "105"],
    }}}


def book_payload():
    return {"error": [], "result": {"XXBTZUSD": {
        "bids": [["100.1", "2", "1735600000"], ["99.8", "1", "1735600000"]],
        "asks": [["100.2", "3", "1735600000"], ["100.5", "1", "1735600000"]],
    }, "last": 12345}}


class KrakenSpotTests(unittest.TestCase):
    @patch("central.kraken_spot.urlopen")
    def test_returns_ticker_and_order_book_with_venue_provenance(self, mocked):
        def response(request, timeout=8):
            return FakeResponse(book_payload() if "/Depth?" in request.full_url else ticker_payload())
        mocked.side_effect = response
        result = fetch_spot_context("xbtusd")
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["venue"], "kraken")
        self.assertEqual(result["market"], "Kraken Spot")
        self.assertEqual(result["symbol"], "XBTUSD")
        self.assertEqual(result["ticker_24h"]["pair"], "XXBTZUSD")
        self.assertEqual(result["ticker_24h"]["volume_24h_base"], 250.0)
        self.assertEqual(result["ticker_24h"]["trades_24h"], 2400)
        self.assertAlmostEqual(result["ticker_24h"]["spread_bps"], (100.2 - 100.1) / 100.15 * 10000)
        self.assertEqual(result["order_book"]["status"], "available")
        self.assertEqual(result["order_book"]["levels_received"], 2)
        self.assertEqual(result["execution"], "disabled")
        self.assertTrue(result["limitations"])

    @patch("central.kraken_spot.urlopen")
    def test_one_endpoint_failure_returns_partial_context(self, mocked):
        def response(request, timeout=8):
            if "/Depth?" in request.full_url:
                raise URLError("offline")
            return FakeResponse(ticker_payload())
        mocked.side_effect = response
        result = fetch_spot_context("XBTUSD")
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["data_quality"]["ticker_24h"], "available")
        self.assertEqual(result["data_quality"]["order_book"], "unavailable")

    @patch("central.kraken_spot.urlopen", side_effect=URLError("offline"))
    def test_both_endpoints_unavailable_raise_safe_error(self, mocked):
        with self.assertRaises(KrakenDataError):
            fetch_spot_context("XBTUSD")

    @patch("central.kraken_spot.urlopen")
    def test_rejects_invalid_pair_before_network(self, mocked):
        with self.assertRaises(ValueError):
            fetch_spot_context("BTC/USD")
        mocked.assert_not_called()

    @patch("central.kraken_spot.urlopen")
    def test_rejects_crossed_order_book_but_keeps_ticker(self, mocked):
        crossed = {"error": [], "result": {"XXBTZUSD": {
            "bids": [["101", "1", "1"]], "asks": [["100", "1", "1"]]
        }}}
        def response(request, timeout=8):
            return FakeResponse(crossed if "/Depth?" in request.full_url else ticker_payload())
        mocked.side_effect = response
        result = fetch_spot_context("XBTUSD")
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(result["order_book"])
        self.assertEqual(result["data_quality"]["ticker_24h"], "available")

    @patch("central.kraken_spot.urlopen")
    def test_rejects_ambiguous_multi_pair_response(self, mocked):
        payload = {"error": [], "result": {"XXBTZUSD": ticker_payload()["result"]["XXBTZUSD"],
                                           "XETHZUSD": ticker_payload()["result"]["XXBTZUSD"]}}
        mocked.return_value = FakeResponse(payload)
        with self.assertRaises(KrakenDataError):
            fetch_spot_context("XBTUSD")


    @patch("central.kraken_spot.urlopen")
    def test_rejects_malformed_24h_trade_count_without_failing_book(self, mocked):
        malformed = {"error": [], "result": {"XXBTZUSD": {
            **ticker_payload()["result"]["XXBTZUSD"], "t": [1000, "not-an-integer"]
        }}}
        def response(request, timeout=8):
            return FakeResponse(book_payload() if "/Depth?" in request.full_url else malformed)
        mocked.side_effect = response
        result = fetch_spot_context("XBTUSD")
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(result["ticker_24h"])
        self.assertEqual(result["data_quality"]["order_book"], "available")


    @patch("central.kraken_spot._fetch_json")
    def test_ohlc_returns_only_closed_candles_and_preserves_source_semantics(self, fetch):
        base = 1767225600
        rows = [
            [base + index * 3600, "100", "102", "99", "101", "100.5", "12.5", "10"]
            for index in range(61)
        ]
        last_completed = base + 59 * 3600
        fetch.return_value = {"last": last_completed, "XXBTZUSD": rows}
        candles, meta = fetch_spot_ohlc("XBTUSD", "1h", 60)
        self.assertEqual(len(candles), 60)
        self.assertEqual(candles[0][0], base * 1000)
        self.assertEqual(candles[-1][0], last_completed * 1000)
        self.assertEqual(candles[-1][5], "12.5")
        self.assertEqual(candles[-1][6] - candles[-1][0], 3_599_999)
        self.assertEqual(meta["venue"], "kraken")
        self.assertEqual(meta["latest_closed_candle_trade_count"], 10)
        self.assertEqual(meta["latest_closed_candle_vwap"], 100.5)
        self.assertEqual(meta["taker_buy_volume"], "unavailable_from_public_OHLC")
        fetch.assert_called_once_with("OHLC", {"pair": "XBTUSD", "interval": 60})

    @patch("central.kraken_spot._fetch_json")
    def test_ohlc_rejects_insufficient_closed_history(self, fetch):
        base = 1767225600
        rows = [
            [base + index * 3600, "100", "102", "99", "101", "100.5", "12.5", "10"]
            for index in range(59)
        ]
        fetch.return_value = {"last": base + 58 * 3600, "XXBTZUSD": rows}
        with self.assertRaises(KrakenDataError):
            fetch_spot_ohlc("XBTUSD", "1h", 100)

    @patch("central.kraken_spot._fetch_json")
    def test_ohlc_rejects_unsupported_interval_before_network(self, fetch):
        with self.assertRaises(ValueError):
            fetch_spot_ohlc("XBTUSD", "3m", 100)
        fetch.assert_not_called()


    @patch("central.kraken_spot._fetch_json")
    def test_kraken_closed_ohlc_candles_pass_technical_analyzer_without_fake_taker_flow(self, fetch):
        base = 1767225600
        rows = [
            [base + index * 3600, "100", "102", "99", str(100 + (index % 3) * 0.1), "100.5", "12.5", "10"]
            for index in range(61)
        ]
        fetch.return_value = {"last": base + 59 * 3600, "XXBTZUSD": rows}
        candles, meta = fetch_spot_ohlc("XBTUSD", "1h", 60)
        snapshot = analyze_klines("XBTUSD", "1h", candles)
        self.assertEqual(snapshot["technical_evidence"]["sample_size"], 60)
        self.assertEqual(snapshot["volume_evidence"]["volume_type"], "source_reported")
        self.assertIsNone(snapshot["indicators"]["taker_buy_ratio_20"])
        self.assertIsNone(snapshot["indicators"]["taker_buy_quote_ratio_20"])
        self.assertIsNone(snapshot["quote_volume"])
        self.assertIsNone(snapshot["trade_count"])
        self.assertEqual(meta["venue"], "kraken")


if __name__ == "__main__":
    unittest.main()
