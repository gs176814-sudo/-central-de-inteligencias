import json
import unittest
from datetime import datetime, timedelta, timezone
from urllib.error import URLError
from unittest.mock import patch

from central.binance_options import OptionsDataError, fetch_options_context


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload


def fixtures():
    now = datetime.now(timezone.utc)
    expiries = [now + timedelta(days=d) for d in (7, 14, 21)]
    symbols = []
    marks = []
    for expiry in expiries:
        expiry_ms = int(expiry.timestamp() * 1000)
        expiry_code = expiry.strftime("%y%m%d")
        for side, suffix in (("CALL", "C"), ("PUT", "P")):
            for strike in (90, 100, 110):
                symbol = f"BTC-{expiry_code}-{strike}-{suffix}"
                symbols.append({
                    "symbol": symbol, "underlying": "BTCUSDT",
                    "expiryDate": expiry_ms, "strikePrice": str(strike),
                    "side": side, "status": "TRADING", "unit": 1,
                    "contractType": "CRYPTO_OPTIONS",
                })
                marks.append({
                    "symbol": symbol, "markPrice": "5.0", "markIV": "0.5",
                    "bidIV": "0.45", "askIV": "0.55", "delta": "0.5",
                    "gamma": "0.1", "theta": "-0.2", "vega": "0.3",
                })
    return (
        {"optionSymbols": symbols},
        {"indexPrice": "100.0", "time": int(now.timestamp() * 1000)},
        marks,
    )


class BinanceOptionsContextTests(unittest.TestCase):
    @patch("central.binance_options.urlopen")
    def test_returns_near_money_contracts_with_greeks_and_iv(self, mocked):
        exchange, index, marks = fixtures()

        def response(request, timeout=8):
            if "/exchangeInfo" in request.full_url:
                return FakeResponse(exchange)
            if "/index?" in request.full_url:
                return FakeResponse(index)
            if "/mark" in request.full_url:
                return FakeResponse(marks)
            raise AssertionError(request.full_url)

        mocked.side_effect = response
        result = fetch_options_context("btcusdt")
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["underlying"], "BTCUSDT")
        self.assertEqual(result["active_contract_count"], 18)
        self.assertEqual(result["selected_contract_count"], 18)
        self.assertEqual(result["selection_basis"], "underlying_index_price")
        self.assertTrue(all(item["mark_status"] == "available" for item in result["contracts"]))
        self.assertAlmostEqual(result["contracts"][0]["mark_iv_pct"], 50.0)
        self.assertAlmostEqual(result["contracts"][0]["bid_iv_pct"], 45.0)
        self.assertAlmostEqual(result["contracts"][0]["ask_iv_pct"], 55.0)
        self.assertIn("delta", result["contracts"][0])
        self.assertEqual(result["execution"], "disabled")

    @patch("central.binance_options.urlopen")
    def test_index_failure_returns_partial_with_explicit_proxy_selection(self, mocked):
        exchange, index, marks = fixtures()

        def response(request, timeout=8):
            if "/exchangeInfo" in request.full_url:
                return FakeResponse(exchange)
            if "/index?" in request.full_url:
                raise URLError("index temporarily unavailable")
            return FakeResponse(marks)

        mocked.side_effect = response
        result = fetch_options_context("BTCUSDT")
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(result["underlying_index_price"])
        self.assertEqual(result["selection_basis"], "median_strike_proxy_without_index")
        self.assertTrue(any("mediana" in item.lower() for item in result["limitations"]))

    @patch("central.binance_options.urlopen")
    def test_rejects_invalid_underlying_before_network(self, mocked):
        with self.assertRaises(ValueError):
            fetch_options_context("BTC/USDT")
        mocked.assert_not_called()

    @patch("central.binance_options.urlopen", side_effect=URLError("offline"))
    def test_catalog_failure_raises_safe_error(self, mocked):
        with self.assertRaises(OptionsDataError):
            fetch_options_context("BTCUSDT")


if __name__ == "__main__":
    unittest.main()
