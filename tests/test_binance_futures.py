import json
import unittest
from urllib.error import URLError
from unittest.mock import patch

from central.binance_futures import FuturesDataError, fetch_futures_context, _parse_futures_klines


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self): return self.payload


def mark_payload(funding="0.00010000"):
    return {"symbol":"BTCUSDT","markPrice":"100.2","indexPrice":"100.0",
            "lastFundingRate":funding,"nextFundingTime":1790000000000,"time":1789999000000}


def oi_payload():
    return {"symbol":"BTCUSDT","openInterest":"10.0","time":1789999000000}


def book_payload():
    return {"lastUpdateId":123,"E":1789999000000,"T":1789999000000,
            "bids":[["100.1","2"],["99.5","1"]],"asks":[["100.2","3"],["101.0","1"]]}


def ticker_payload():
    return {"symbol":"BTCUSDT","priceChangePercent":"1.25","quoteVolume":"1234000",
            "lastPrice":"100.2","highPrice":"105","lowPrice":"95","count":2345,"closeTime":1789999000000}


def response_for(request, funding="0.00010000", book=None, ticker=None, fail=()):
    url=request.full_url
    if "/premiumIndex?" in url:
        if "mark" in fail: raise URLError("mark unavailable")
        return FakeResponse(mark_payload(funding))
    if "/openInterest?" in url:
        if "open_interest" in fail: raise URLError("open interest unavailable")
        return FakeResponse(oi_payload())
    if "/depth?" in url:
        if "order_book" in fail: raise URLError("depth unavailable")
        return FakeResponse(book if book is not None else book_payload())
    if "/ticker/24hr?" in url:
        if "ticker_24h" in fail: raise URLError("ticker unavailable")
        return FakeResponse(ticker if ticker is not None else ticker_payload())
    raise AssertionError(url)


class BinanceFuturesContextTests(unittest.TestCase):
    @patch("central.binance_futures.urlopen")
    def test_returns_mark_basis_funding_oi_order_book_and_ticker(self, mocked):
        mocked.side_effect=lambda request,timeout=6: response_for(request)
        result=fetch_futures_context("btcusdt")
        self.assertEqual(result["status"],"available")
        self.assertEqual(result["symbol"],"BTCUSDT")
        self.assertAlmostEqual(result["mark_index_basis_pct"],0.2)
        self.assertAlmostEqual(result["last_funding_rate_pct"],0.01)
        self.assertEqual(result["funding_bias"],"longs_pay_shorts")
        self.assertEqual(result["open_interest_contracts"],10.0)
        self.assertAlmostEqual(result["open_interest_notional_usdt_estimate"],1002.0)
        self.assertEqual(result["order_book"]["status"],"available")
        self.assertAlmostEqual(result["order_book"]["spread_bps"],(100.2-100.1)/100.15*10000)
        self.assertAlmostEqual(result["order_book"]["bid_depth_quote_1pct"],299.7)
        self.assertAlmostEqual(result["order_book"]["ask_depth_quote_1pct"],401.6)
        self.assertAlmostEqual(result["ticker_24h"]["price_change_pct"],1.25)
        self.assertEqual(result["ticker_24h"]["quote_volume_usdt"],1234000.0)
        self.assertEqual(result["data_quality"]["order_book"],"available")
        self.assertEqual(result["execution"],"disabled")
        self.assertTrue(result["limitations"])

    @patch("central.binance_futures.urlopen")
    def test_btcbrl_request_uses_listed_btcusdt_contract_and_discloses_quote_mapping(self, mocked):
        mocked.side_effect=lambda request,timeout=6: response_for(request)
        result=fetch_futures_context("BTC/BRL")
        self.assertEqual(result["requested_symbol"],"BTC/BRL")
        self.assertEqual(result["symbol"],"BTCUSDT")
        self.assertIn("não possui contrato BTCBRL", result["quote_mapping_note"])

    def test_closed_futures_candles_return_multitimeframe_evidence(self):
        rows=[]
        start=1760000000000
        for i in range(60):
            close=100+i*0.2
            rows.append([start+i*3600000,"100",str(close+1),str(close-1),str(close),
                         "10",start+(i+1)*3600000-1,"1000","100","6","600","0"])
        result=_parse_futures_klines(rows,"1h")
        self.assertEqual(result["status"],"available")
        self.assertEqual(result["interval"],"1h")
        self.assertEqual(result["structure"],"bullish")
        self.assertGreater(result["taker_buy_ratio"],0.5)
        self.assertGreater(result["volume_vs_20_average"],0)

    @patch("central.binance_futures.urlopen")
    def test_negative_funding_identifies_shorts_paying_longs(self, mocked):
        mocked.side_effect=lambda request,timeout=6: response_for(request,funding="-0.00020000")
        result=fetch_futures_context("BTCUSDT")
        self.assertEqual(result["funding_bias"],"shorts_pay_longs")
        self.assertAlmostEqual(result["last_funding_rate_pct"],-0.02)

    @patch("central.binance_futures.urlopen")
    def test_one_core_endpoint_failure_returns_partial_context(self, mocked):
        mocked.side_effect=lambda request,timeout=6: response_for(request,fail=("open_interest",))
        result=fetch_futures_context("BTCUSDT")
        self.assertEqual(result["status"],"partial")
        self.assertIsNotNone(result["mark_price"])
        self.assertIsNone(result["open_interest_contracts"])
        self.assertEqual(result["data_quality"]["order_book"],"available")
        self.assertTrue(any("falharam" in item.lower() for item in result["limitations"]))

    @patch("central.binance_futures.urlopen")
    def test_invalid_mark_response_degrades_to_partial_when_open_interest_is_valid(self, mocked):
        def response(request,timeout=6):
            if "/premiumIndex?" in request.full_url: return FakeResponse({**mark_payload(),"markPrice":"NaN"})
            return response_for(request)
        mocked.side_effect=response
        result=fetch_futures_context("BTCUSDT")
        self.assertEqual(result["status"],"partial")
        self.assertIsNone(result["mark_price"])
        self.assertEqual(result["open_interest_contracts"],10.0)

    @patch("central.binance_futures.urlopen")
    def test_non_finite_funding_rate_degrades_to_partial_context(self, mocked):
        def response(request,timeout=6):
            if "/premiumIndex?" in request.full_url: return FakeResponse(mark_payload("NaN"))
            return response_for(request)
        mocked.side_effect=response
        result=fetch_futures_context("BTCUSDT")
        self.assertEqual(result["status"],"partial")
        self.assertIsNone(result["last_funding_rate"])
        self.assertEqual(result["open_interest_contracts"],10.0)

    @patch("central.binance_futures.urlopen")
    def test_crossed_order_book_is_rejected_without_discarding_core_context(self, mocked):
        crossed={**book_payload(),"bids":[["101","1"]],"asks":[["100","1"]]}
        mocked.side_effect=lambda request,timeout=6: response_for(request,book=crossed)
        result=fetch_futures_context("BTCUSDT")
        self.assertEqual(result["status"],"available")
        self.assertIsNone(result["order_book"])
        self.assertEqual(result["data_quality"]["order_book"],"unavailable")
        self.assertTrue(any("cruzado" in item.lower() for item in result["limitations"]))

    @patch("central.binance_futures.urlopen")
    def test_optional_ticker_failure_does_not_hide_valid_core_data(self, mocked):
        mocked.side_effect=lambda request,timeout=6: response_for(request,fail=("ticker_24h",))
        result=fetch_futures_context("BTCUSDT")
        self.assertEqual(result["status"],"available")
        self.assertIsNone(result["ticker_24h"])
        self.assertEqual(result["data_quality"]["ticker_24h"],"unavailable")

    @patch("central.binance_futures.urlopen",side_effect=URLError("offline"))
    def test_both_core_endpoints_unavailable_raise_safe_error(self,mocked):
        with self.assertRaises(FuturesDataError): fetch_futures_context("BTCUSDT")

    @patch("central.binance_futures.urlopen")
    def test_rejects_invalid_symbol_before_network(self,mocked):
        with self.assertRaises(ValueError): fetch_futures_context("BTC/USDT")
        mocked.assert_not_called()


if __name__ == "__main__":
    unittest.main()
