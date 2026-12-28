import json
import unittest
from urllib.error import URLError
from unittest.mock import patch

from central.binance_margin import MarginDataError, fetch_margin_context


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload


def pair_payload():
    return [{
        "symbol": "BTCUSDT", "base": "BTC", "quote": "USDT",
        "isMarginTrade": True, "isBuyAllowed": True, "isSellAllowed": False,
    }]


def index_payload():
    return {"symbol": "BTCUSDT", "price": "100.5", "calcTime": 1789999000000}


class BinanceMarginContextTests(unittest.TestCase):
    @patch("central.binance_margin.urlopen")
    def test_returns_cross_margin_eligibility_and_price_index(self, mocked):
        def response(request, timeout=6):
            self.assertEqual(request.get_header("X-mbx-apikey"), "test-key")
            if "/allPairs?" in request.full_url:
                return FakeResponse(pair_payload())
            if "/priceIndex?" in request.full_url:
                return FakeResponse(index_payload())
            raise AssertionError(request.full_url)
        mocked.side_effect = response
        result = fetch_margin_context("btcusdt", "test-key")
        self.assertEqual(result["status"], "available")
        self.assertTrue(result["cross_margin_pair_available"])
        self.assertTrue(result["buy_allowed_by_pair"])
        self.assertFalse(result["sell_allowed_by_pair"])
        self.assertAlmostEqual(result["margin_price_index"], 100.5)
        self.assertEqual(result["base_asset"], "BTC")
        self.assertEqual(result["execution"], "disabled")

    @patch("central.binance_margin.urlopen")
    def test_non_marginable_pair_is_explicit_false_not_missing(self, mocked):
        def response(request, timeout=6):
            return FakeResponse([] if "/allPairs?" in request.full_url else index_payload())
        mocked.side_effect = response
        result = fetch_margin_context("BTCUSDT", "test-key")
        self.assertEqual(result["status"], "available")
        self.assertFalse(result["cross_margin_pair_available"])
        self.assertFalse(result["buy_allowed_by_pair"])
        self.assertAlmostEqual(result["margin_price_index"], 100.5)

    @patch("central.binance_margin.urlopen")
    def test_pair_endpoint_failure_returns_partial_when_index_exists(self, mocked):
        def response(request, timeout=6):
            if "/allPairs?" in request.full_url:
                raise URLError("temporarily unavailable")
            return FakeResponse(index_payload())
        mocked.side_effect = response
        result = fetch_margin_context("BTCUSDT", "test-key")
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(result["cross_margin_pair_available"])
        self.assertAlmostEqual(result["margin_price_index"], 100.5)

    @patch("central.binance_margin.urlopen")
    def test_rejects_invalid_symbol_before_network(self, mocked):
        with self.assertRaises(ValueError):
            fetch_margin_context("BTC/USDT", "test-key")
        mocked.assert_not_called()

    @patch("central.binance_margin.urlopen")
    def test_requires_api_key_without_exposing_it(self, mocked):
        with patch.dict("os.environ", {"BINANCE_API_KEY": ""}, clear=False):
            with self.assertRaises(MarginDataError):
                fetch_margin_context("BTCUSDT", "")
        mocked.assert_not_called()

    @patch("central.binance_margin.urlopen", side_effect=URLError("offline"))
    def test_both_market_data_endpoints_unavailable_raise_safe_error(self, mocked):
        with self.assertRaises(MarginDataError):
            fetch_margin_context("BTCUSDT", "test-key")


if __name__ == "__main__":
    unittest.main()
