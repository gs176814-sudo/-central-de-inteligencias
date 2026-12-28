import json
import unittest
from urllib.error import URLError
from unittest.mock import patch

from central.binance_futures import FuturesDataError, fetch_futures_context


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload


def mark_payload(funding="0.00010000"):
    return {
        "symbol": "BTCUSDT", "markPrice": "100.2", "indexPrice": "100.0",
        "lastFundingRate": funding, "nextFundingTime": 1790000000000,
        "time": 1789999000000,
    }


def oi_payload():
    return {"symbol": "BTCUSDT", "openInterest": "10.0", "time": 1789999000000}


class BinanceFuturesContextTests(unittest.TestCase):
    @patch("central.binance_futures.urlopen")
    def test_returns_mark_basis_funding_and_open_interest(self, mocked):
        def response(request, timeout=6):
            url = request.full_url
            if "/premiumIndex?" in url:
                return FakeResponse(mark_payload())
            if "/openInterest?" in url:
                return FakeResponse(oi_payload())
            raise AssertionError(url)
        mocked.side_effect = response
        result = fetch_futures_context("btcusdt")
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["symbol"], "BTCUSDT")
        self.assertAlmostEqual(result["mark_index_basis_pct"], 0.2)
        self.assertAlmostEqual(result["last_funding_rate_pct"], 0.01)
        self.assertEqual(result["funding_bias"], "longs_pay_shorts")
        self.assertEqual(result["open_interest_contracts"], 10.0)
        self.assertAlmostEqual(result["open_interest_notional_usdt_estimate"], 1002.0)
        self.assertEqual(result["execution"], "disabled")
        self.assertTrue(result["limitations"])

    @patch("central.binance_futures.urlopen")
    def test_negative_funding_identifies_shorts_paying_longs(self, mocked):
        def response(request, timeout=6):
            return FakeResponse(mark_payload("-0.00020000") if "/premiumIndex?" in request.full_url else oi_payload())
        mocked.side_effect = response
        result = fetch_futures_context("BTCUSDT")
        self.assertEqual(result["funding_bias"], "shorts_pay_longs")
        self.assertAlmostEqual(result["last_funding_rate_pct"], -0.02)

    @patch("central.binance_futures.urlopen")
    def test_one_failed_endpoint_returns_partial_context(self, mocked):
        def response(request, timeout=6):
            if "/premiumIndex?" in request.full_url:
                return FakeResponse(mark_payload())
            raise URLError("temporary unavailable")
        mocked.side_effect = response
        result = fetch_futures_context("BTCUSDT")
        self.assertEqual(result["status"], "partial")
        self.assertIsNotNone(result["mark_price"])
        self.assertIsNone(result["open_interest_contracts"])
        self.assertTrue(any("failed" in item.lower() or "falhou" in item.lower() for item in result["limitations"]))

    @patch("central.binance_futures.urlopen")
    def test_invalid_mark_response_degrades_to_partial_when_open_interest_is_valid(self, mocked):
        def response(request, timeout=6):
            if "/premiumIndex?" in request.full_url:
                return FakeResponse({**mark_payload(), "markPrice": "NaN"})
            return FakeResponse(oi_payload())
        mocked.side_effect = response
        result = fetch_futures_context("BTCUSDT")
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(result["mark_price"])
        self.assertEqual(result["open_interest_contracts"], 10.0)

    @patch("central.binance_futures.urlopen", side_effect=URLError("offline"))
    def test_both_endpoints_unavailable_raise_safe_error(self, mocked):
        with self.assertRaises(FuturesDataError):
            fetch_futures_context("BTCUSDT")

    @patch("central.binance_futures.urlopen")
    def test_rejects_invalid_symbol_before_network(self, mocked):
        with self.assertRaises(ValueError):
            fetch_futures_context("BTC/USDT")
        mocked.assert_not_called()

    @patch("central.binance_futures.urlopen")
    def test_non_finite_funding_rate_degrades_to_partial_context(self, mocked):
        def response(request, timeout=6):
            return FakeResponse(mark_payload("NaN") if "/premiumIndex?" in request.full_url else oi_payload())
        mocked.side_effect = response
        result = fetch_futures_context("BTCUSDT")
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(result["last_funding_rate"])
        self.assertEqual(result["open_interest_contracts"], 10.0)


if __name__ == "__main__":
    unittest.main()
