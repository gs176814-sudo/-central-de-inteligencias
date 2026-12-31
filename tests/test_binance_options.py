import json
import unittest
from datetime import datetime, timedelta, timezone
from urllib.error import URLError
from urllib.parse import parse_qs, urlparse
from unittest.mock import patch

from central.binance_options import OptionsDataError, fetch_options_context


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self): return self.payload


def fixtures():
    now = datetime.now(timezone.utc)
    expiries = [now + timedelta(days=d) for d in (7, 14, 21)]
    symbols, marks = [], []
    for expiry in expiries:
        expiry_ms = int(expiry.timestamp() * 1000)
        expiry_code = expiry.strftime("%y%m%d")
        for side, suffix in (("CALL", "C"), ("PUT", "P")):
            for strike in (90, 100, 110):
                symbol = f"BTC-{expiry_code}-{strike}-{suffix}"
                symbols.append({
                    "symbol": symbol, "underlying": "BTCUSDT", "expiryDate": expiry_ms,
                    "strikePrice": str(strike), "side": side, "status": "TRADING",
                    "unit": 1, "contractType": "CRYPTO_OPTIONS",
                })
                marks.append({
                    "symbol": symbol, "markPrice": "5.0", "markIV": "0.5",
                    "bidIV": "0.45", "askIV": "0.55", "delta": "0.5",
                    "gamma": "0.1", "theta": "-0.2", "vega": "0.3",
                })
    return {"optionSymbols": symbols}, {"indexPrice": "100.0", "time": int(now.timestamp() * 1000)}, marks


def depth_payload(crossed=False):
    bids, asks = [["4.9", "3"], ["4.8", "2"]], [["5.1", "4"], ["5.2", "1"]]
    if crossed:
        bids, asks = [["5.2", "3"]], [["5.1", "4"]]
    return {"lastUpdateId": 123, "T": int(datetime.now(timezone.utc).timestamp() * 1000),
            "bids": bids, "asks": asks}


def ticker_payload(symbol):
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    return {"symbol":symbol,"priceChangePercent":"3.714","lastPrice":"165","open":"35",
            "high":"190","low":"35","volume":"37.71","amount":"3817.9",
            "bidPrice":"150","askPrice":"155","openTime":now_ms-86400000,
            "closeTime":now_ms,"tradeCount":21}


def response_for(request, exchange, index, marks, fail_depth=False, crossed=False, fail_ticker=False, invalid_ticker=False):
    url = request.full_url
    if "/exchangeInfo" in url: return FakeResponse(exchange)
    if "/index?" in url: return FakeResponse(index)
    if "/mark" in url: return FakeResponse(marks)
    if "/depth?" in url:
        if fail_depth: raise URLError("depth unavailable")
        return FakeResponse(depth_payload(crossed))
    if "/ticker?" in url:
        if fail_ticker: raise URLError("ticker unavailable")
        symbol = parse_qs(urlparse(url).query).get("symbol", [""])[0]
        payload = ticker_payload(symbol)
        if invalid_ticker: payload["volume"] = "NaN"
        return FakeResponse([payload])
    raise AssertionError(url)


class BinanceOptionsContextTests(unittest.TestCase):
    @patch("central.binance_options.urlopen")
    def test_returns_near_money_contracts_greeks_iv_and_nearest_expiry_books(self, mocked):
        exchange, index, marks = fixtures()
        mocked.side_effect=lambda request,timeout=8: response_for(request,exchange,index,marks)
        result=fetch_options_context("btcusdt")
        self.assertEqual(result["status"],"available")
        self.assertEqual(result["underlying"],"BTCUSDT")
        self.assertEqual(result["active_contract_count"],18)
        self.assertEqual(result["selected_contract_count"],18)
        self.assertEqual(result["selection_basis"],"underlying_index_price")
        self.assertTrue(all(item["mark_status"]=="available" for item in result["contracts"]))
        self.assertAlmostEqual(result["contracts"][0]["mark_iv_pct"],50.0)
        self.assertAlmostEqual(result["contracts"][0]["bid_iv_pct"],45.0)
        self.assertAlmostEqual(result["contracts"][0]["ask_iv_pct"],55.0)
        self.assertIn("delta",result["contracts"][0])
        self.assertEqual(result["liquidity_sample_status"],"available")
        self.assertEqual(len(result["liquidity_sample"]),2)
        self.assertTrue(all(item["status"]=="available" for item in result["liquidity_sample"]))
        self.assertGreater(result["liquidity_sample"][0]["spread_pct"],0)
        self.assertEqual(result["liquidity_ticker_status"],"available")
        self.assertEqual(result["liquidity_sample"][0]["ticker_24h"]["volume_contracts"],37.71)
        self.assertEqual(result["liquidity_sample"][0]["ticker_24h"]["amount_quote"],3817.9)
        self.assertEqual(result["liquidity_sample"][0]["ticker_24h"]["trade_count"],21)
        self.assertEqual(result["execution"],"disabled")

    @patch("central.binance_options.urlopen")
    def test_index_failure_returns_partial_with_explicit_proxy_selection(self, mocked):
        exchange,index,marks=fixtures()
        def response(request,timeout=8):
            if "/exchangeInfo" in request.full_url: return FakeResponse(exchange)
            if "/index?" in request.full_url: raise URLError("index temporarily unavailable")
            if "/depth?" in request.full_url: return FakeResponse(depth_payload())
            return FakeResponse(marks)
        mocked.side_effect=response
        result=fetch_options_context("BTCUSDT")
        self.assertEqual(result["status"],"partial")
        self.assertIsNone(result["underlying_index_price"])
        self.assertEqual(result["selection_basis"],"median_strike_proxy_without_index")
        self.assertTrue(any("mediana" in item.lower() for item in result["limitations"]))
        self.assertEqual(result["liquidity_sample_status"],"available")

    @patch("central.binance_options.urlopen")
    def test_depth_failure_is_reported_without_discarding_valid_greeks(self, mocked):
        exchange,index,marks=fixtures()
        mocked.side_effect=lambda request,timeout=8: response_for(request,exchange,index,marks,fail_depth=True)
        result=fetch_options_context("BTCUSDT")
        self.assertEqual(result["status"],"available")
        self.assertEqual(result["liquidity_sample_status"],"unavailable")
        self.assertEqual(result["liquidity_ticker_status"],"available")
        self.assertTrue(all(item["status"]=="unavailable" for item in result["liquidity_sample"]))

    @patch("central.binance_options.urlopen")
    def test_ticker_failure_does_not_discard_valid_book_or_greeks(self, mocked):
        exchange,index,marks=fixtures()
        mocked.side_effect=lambda request,timeout=8: response_for(
            request,exchange,index,marks,fail_ticker=True
        )
        result=fetch_options_context("BTCUSDT")
        self.assertEqual(result["status"],"available")
        self.assertEqual(result["liquidity_sample_status"],"available")
        self.assertEqual(result["liquidity_ticker_status"],"unavailable")
        self.assertTrue(all(item["ticker_24h"]["status"]=="unavailable" for item in result["liquidity_sample"]))

    @patch("central.binance_options.urlopen")
    def test_invalid_ticker_volume_is_rejected_without_discarding_book(self, mocked):
        exchange,index,marks=fixtures()
        mocked.side_effect=lambda request,timeout=8: response_for(
            request,exchange,index,marks,invalid_ticker=True
        )
        result=fetch_options_context("BTCUSDT")
        self.assertEqual(result["status"],"available")
        self.assertEqual(result["liquidity_sample_status"],"available")
        self.assertEqual(result["liquidity_ticker_status"],"unavailable")
        self.assertTrue(any("ticker" in item.lower() for item in result["limitations"]))

    @patch("central.binance_options.urlopen")
    def test_crossed_option_book_is_rejected(self, mocked):
        exchange,index,marks=fixtures()
        mocked.side_effect=lambda request,timeout=8: response_for(request,exchange,index,marks,crossed=True)
        result=fetch_options_context("BTCUSDT")
        self.assertEqual(result["status"],"available")
        self.assertEqual(result["liquidity_sample_status"],"unavailable")
        self.assertTrue(any("cruzado" in item.get("reason","").lower() for item in result["liquidity_sample"]))

    @patch("central.binance_options.urlopen")
    def test_rejects_invalid_underlying_before_network(self, mocked):
        with self.assertRaises(ValueError): fetch_options_context("BTC/USDT")
        mocked.assert_not_called()

    @patch("central.binance_options.urlopen",side_effect=URLError("offline"))
    def test_catalog_failure_raises_safe_error(self,mocked):
        with self.assertRaises(OptionsDataError): fetch_options_context("BTCUSDT")


if __name__ == "__main__":
    unittest.main()
