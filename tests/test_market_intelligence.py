import json
import unittest
from datetime import datetime, timezone, timedelta
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse


from central.market_intelligence import analyze_klines, evaluate_radar_data_gates, fetch_klines, fetch_spot_24h_ticker, validate_request, MarketDataError


class JsonResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self): return self.payload


def spot_ticker_payload(symbol="BTCUSDT", close_offset_ms=0):
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    close_time = now_ms - close_offset_ms
    return {
        "symbol": symbol, "priceChangePercent": "1.25", "lastPrice": "101.0",
        "weightedAvgPrice": "100.2", "highPrice": "105.0", "lowPrice": "95.0",
        "volume": "1200.5", "quoteVolume": "120500.25",
        "bidPrice": "100.9", "bidQty": "3.0", "askPrice": "101.0", "askQty": "2.0",
        "openTime": close_time - 86_400_000, "closeTime": close_time,
        "count": 4321,
    }


def make_candles(closes):
    rows = []
    for index, close in enumerate(closes):
        timestamp = 1_700_000_000_000 + index * 3_600_000
        rows.append([
            timestamp, str(close - 0.2), str(close + 0.5),
            str(close - 0.5), str(close), "10",
            timestamp + 3_599_999, "100", 1, "5", "50", "0",
        ])
    return rows


class MarketIntelligenceTests(unittest.TestCase):
    def test_radar_data_gates_approve_fresh_snapshot_with_verified_spot_book(self):
        snapshot = {
            "freshness_status": "fresh",
            "freshness_reason": None,
            "technical_evidence": {"status": "validated", "sample_size": 100, "ohlc_validation": "passed", "chronological_order": "strictly_increasing", "timestamp_validation": "passed"},
            "volume_evidence": {"status": "available", "latest_closed_candle_volume": 10.0},
            "indicators": {"average_volume20": 10.0},
            "liquidity_status": "available",
            "liquidity": {
                "spread_bps": 20.0,
                "mid_price": 100.0,
                "best_bid": 99.9,
                "best_ask": 100.1,
                "bid_depth_quote_1pct": 1500.0,
                "ask_depth_quote_1pct": 1200.0,
                "depth_imbalance": 300 / 2700,
                "observed_at": datetime.now(timezone.utc).isoformat(),
                "observed_at_source": "local_receipt_time",
            },
        }
        result = evaluate_radar_data_gates(snapshot)
        self.assertEqual(result["status"], "approved")
        self.assertEqual(result["reasons"], [])
        self.assertTrue(result["checks"]["freshness"])
        self.assertTrue(result["checks"]["book_timestamp_verified"])

    def test_radar_data_gates_reject_stale_missing_or_inconsistent_market_data(self):
        valid_liquidity = {
            "spread_bps": 20.0,
            "mid_price": 100.0,
            "best_bid": 99.9,
            "best_ask": 100.1,
            "bid_depth_quote_1pct": 1500.0,
            "ask_depth_quote_1pct": 1200.0,
            "depth_imbalance": 300 / 2700,
            "observed_at": datetime.now(timezone.utc).isoformat(),
            "observed_at_source": "local_receipt_time",
        }
        cases = [
            ("stale", {"freshness_status": "stale", "freshness_reason": "stale_candle",
                       "technical_evidence": {"status": "validated", "sample_size": 100, "ohlc_validation": "passed", "chronological_order": "strictly_increasing", "timestamp_validation": "passed"}, "volume_evidence": {"status": "available", "latest_closed_candle_volume": 10.0},
                       "indicators": {"average_volume20": 10}, "liquidity_status": "available", "liquidity": valid_liquidity}),
            ("missing_book", {"freshness_status": "fresh", "technical_evidence": {"status": "validated", "sample_size": 100, "ohlc_validation": "passed", "chronological_order": "strictly_increasing", "timestamp_validation": "passed"},
                              "volume_evidence": {"status": "available", "latest_closed_candle_volume": 10.0}, "indicators": {"average_volume20": 10},
                              "liquidity_status": "unavailable", "liquidity": None}),
            ("reference_gap", {"freshness_status": "fresh", "technical_evidence": {"status": "validated", "sample_size": 100, "ohlc_validation": "passed", "chronological_order": "strictly_increasing", "timestamp_validation": "passed"},
                               "volume_evidence": {"status": "available", "latest_closed_candle_volume": 10.0}, "indicators": {"average_volume20": 10},
                               "liquidity_status": "available_with_reference_gap",
                               "reference_consistency_warnings": ["desvio de referência"],
                               "liquidity": valid_liquidity}),
            ("invalid_depth", {"freshness_status": "fresh", "technical_evidence": {"status": "validated", "sample_size": 100, "ohlc_validation": "passed", "chronological_order": "strictly_increasing", "timestamp_validation": "passed"},
                               "volume_evidence": {"status": "available", "latest_closed_candle_volume": 10.0}, "indicators": {"average_volume20": 10},
                               "liquidity_status": "available",
                               "liquidity": {**valid_liquidity, "ask_depth_quote_1pct": 0}}),
            ("zero_total_depth", {"freshness_status": "fresh", "liquidity_status": "available",
                                  "liquidity": {**valid_liquidity, "bid_depth_quote_1pct": 0, "ask_depth_quote_1pct": 0, "depth_imbalance": 0}}),
            ("unverified_timestamp", {"freshness_status": "fresh", "technical_evidence": {"status": "validated", "sample_size": 100, "ohlc_validation": "passed", "chronological_order": "strictly_increasing", "timestamp_validation": "passed"},
                                      "volume_evidence": {"status": "available", "latest_closed_candle_volume": 10.0}, "indicators": {"average_volume20": 10},
                                      "liquidity_status": "available",
                                      "liquidity": {**valid_liquidity, "observed_at_source": "unknown"}}),
            ("inconsistent_spread", {"freshness_status": "fresh", "liquidity_status": "available",
                                     "liquidity": {**valid_liquidity, "spread_bps": 4.5}}),
            ("inconsistent_imbalance", {"freshness_status": "fresh", "liquidity_status": "available",
                                        "liquidity": {**valid_liquidity, "depth_imbalance": -0.8}}),
            ("stale_book", {"freshness_status": "fresh", "liquidity_status": "available",
                            "liquidity": {**valid_liquidity, "observed_at": (datetime.now(timezone.utc) - timedelta(seconds=60)).isoformat()}}),
        ]
        for label, snapshot in cases:
            with self.subTest(label=label):
                result = evaluate_radar_data_gates(snapshot)
                self.assertEqual(result["status"], "rejected")
                self.assertTrue(result["reasons"])


    def test_validate_request_normalizes_symbol(self):
        self.assertEqual(validate_request(" btcusdt ", "1h", 100),
                         ("BTCUSDT", "1h", 100))

    def test_accepts_3000_closed_candles_and_rejects_above_project_limit(self):
        self.assertEqual(validate_request("BTCUSDT", "1h", 3000), ("BTCUSDT", "1h", 3000))
        with self.assertRaises(ValueError):
            validate_request("BTCUSDT", "1h", 3001)

    def test_rejects_invalid_interval_and_limit(self):
        with self.assertRaises(ValueError):
            validate_request("BTCUSDT", "10m", 100)
        with self.assertRaises(ValueError):
            validate_request("BTCUSDT", "1h", 20)

    def test_analysis_returns_traceable_read_only_result(self):
        closes = [100.0]
        changes = [1.0, 1.0, 1.0, -1.0, -1.0]
        for index in range(59):
            closes.append(closes[-1] + changes[index % len(changes)])
        candles = make_candles(closes)
        candles[-1][5] = "20"
        result = analyze_klines("BTCUSDT", "1h", candles)
        self.assertEqual(result["bias"], "altista")
        self.assertEqual(result["market"], "Binance Spot")
        self.assertEqual(result["source"], "Binance public market-data API")
        self.assertEqual(result["volume_source_semantics"], "exchange_trade_volume")
        self.assertEqual(result["quote_volume"], 100.0)
        self.assertEqual(result["trade_count"], 1)
        self.assertEqual(result["taker_buy_quote_ratio_pct"], 50.0)
        self.assertEqual(result["indicators"]["volume_vs_avg20"], 2.0)
        self.assertEqual(result["calculation_audit"]["volume_reference_values_previous_20"], [10.0] * 20)
        self.assertEqual(result["price_action"]["breakout_volume_threshold_note"][:4], "1,5x")
        self.assertGreater(result["indicators"]["sma20"], result["indicators"]["sma50"])
        self.assertIn("limitations", result)
        self.assertEqual(result["technical_evidence"]["status"], "validated")
        self.assertEqual(result["technical_evidence"]["continuity_status"], "continuous")
        self.assertEqual(result["technical_evidence"]["gap_count"], 0)
        audit = result["calculation_audit"]
        self.assertEqual(len(audit["rsi14_gains"]), len(closes) - 1)
        self.assertEqual(len(audit["rsi14_losses"]), len(closes) - 1)
        self.assertIn("suavização de Wilder", audit["method"])
        gains, losses = audit["rsi14_gains"], audit["rsi14_losses"]
        average_gain = sum(gains[:14]) / 14
        average_loss = sum(losses[:14]) / 14
        self.assertAlmostEqual(average_gain, audit["rsi14_seed_average_gain"])
        self.assertAlmostEqual(average_loss, audit["rsi14_seed_average_loss"])
        for gain, loss in zip(gains[14:], losses[14:]):
            average_gain = ((average_gain * 13) + gain) / 14
            average_loss = ((average_loss * 13) + loss) / 14
        expected_rsi = 100 - 100 / (1 + average_gain / average_loss) if average_loss else 100
        self.assertAlmostEqual(audit["rsi14_average_gain"], average_gain)
        self.assertAlmostEqual(audit["rsi14_average_loss"], average_loss)
        self.assertAlmostEqual(result["indicators"]["rsi14"], round(expected_rsi, 2))
        self.assertNotIn("order", result)



    def test_radar_gate_rejects_missing_volume_or_technical_evidence(self):
        snapshot = {
            "freshness_status": "fresh",
            "liquidity_status": "available",
            "liquidity": {
                "spread_bps": 4.5, "mid_price": 100.0,
                "bid_depth_quote_1pct": 1500.0, "ask_depth_quote_1pct": 1200.0,
                "observed_at_source": "local_receipt_time",
            },
            "technical_evidence": {"status": "validated", "sample_size": 100, "ohlc_validation": "passed", "chronological_order": "strictly_increasing", "timestamp_validation": "passed"},
            "volume_evidence": {"status": "available", "latest_closed_candle_volume": 10.0},
            "indicators": {"average_volume20": 10.0},
        }
        for field, value in (
            ("volume_evidence", {"status": "unavailable", "reason": "sem histórico", "latest_closed_candle_volume": 10.0}),
            ("technical_evidence", {"status": "unverified"}),
            ("indicators", {"average_volume20": 0}),
        ):
            candidate = {**snapshot, field: value}
            with self.subTest(field=field):
                result = evaluate_radar_data_gates(candidate)
                self.assertEqual(result["status"], "rejected")
                self.assertTrue(result["reasons"])

    def test_volume_baseline_excludes_current_candle_and_reports_taker_buy(self):
        candles = make_candles([100.0] * 60)
        for row in candles[-20:]:
            row[5] = "10"
            row[7] = "100"
            row[8] = "10"
            row[9] = "6"
            row[10] = "60"
        candles[-1][5] = "30"
        candles[-1][7] = "300"
        candles[-1][8] = "30"
        candles[-1][9] = "18"
        candles[-1][10] = "180"
        result = analyze_klines("BTCUSDT", "1h", candles)
        self.assertEqual(result["indicators"]["volume_vs_avg20"], 3.0)
        self.assertEqual(result["indicators"]["average_volume20"], 10.0)
        self.assertEqual(result["indicators"]["taker_buy_ratio_20"], 0.6)
        self.assertEqual(result["indicators"]["taker_buy_quote_ratio_20"], 0.6)
        self.assertEqual(result["indicators"]["quote_volume_20_sum"], 2200.0)
        self.assertEqual(result["indicators"]["trade_count_20_sum"], 220)
        self.assertEqual(result["volume_evidence"]["status"], "available")
        self.assertEqual(result["technical_evidence"]["status"], "validated")


    def test_does_not_infer_taker_flow_when_source_has_no_trade_count(self):
        candles = make_candles([100.0] * 60)
        for row in candles:
            row[8] = "0"
            row[9] = "0"
            row[10] = "0"
        result = analyze_klines("EURUSD", "1h", candles)
        self.assertIsNone(result["indicators"]["taker_buy_ratio_20"])
        self.assertIsNone(result["indicators"]["taker_buy_quote_ratio_20"])


    def test_volume_gate_baseline_preserves_small_asset_precision(self):
        candles = make_candles([100.0] * 60)
        for row in candles:
            row[5] = "0.0000000001"
        candles[-1][5] = "0.0000000002"
        result = analyze_klines("SHIBUSDT", "1h", candles)
        self.assertEqual(result["indicators"]["average_volume20"], 0.0000000001)
        self.assertEqual(result["indicators"]["volume_vs_avg20"], 2.0)
        self.assertEqual(result["volume_evidence"]["status"], "available")

    def test_wilder_rsi_handles_flat_and_one_directional_series(self):
        from central.market_intelligence import _rsi
        self.assertEqual(_rsi([100.0] * 50), 50.0)
        self.assertEqual(_rsi([float(i) for i in range(50)]), 100.0)
        self.assertEqual(_rsi([float(100 - i) for i in range(50)]), 0.0)

    @patch("central.market_intelligence.time.time", return_value=1_700_000_000)
    @patch("central.market_intelligence.urlopen")
    def test_fetch_discards_open_candle_and_keeps_requested_closed_count(self, mocked_urlopen, _):
        now_ms = 1_700_000_000_000
        rows = []
        base = now_ms - 61 * 3_600_000
        for index in range(61):
            open_time = base + index * 3_600_000
            close_time = open_time + 3_599_999 if index < 60 else now_ms + 3_600_000
            rows.append([open_time, "100", "101", "99", "100", "10", close_time])
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return json.dumps(rows).encode("utf-8")
        mocked_urlopen.return_value = Response()
        result = fetch_klines("BTCUSDT", "1h", 60)
        self.assertEqual(len(result), 60)
        self.assertTrue(all(int(row[6]) < now_ms for row in result))
        request = mocked_urlopen.call_args.args[0]
        self.assertEqual(urlparse(request.full_url).hostname, "data-api.binance.vision")
        self.assertEqual(parse_qs(urlparse(request.full_url).query)["limit"], ["61"])

    @patch("central.market_intelligence.time.time", return_value=1_700_000_000)
    @patch("central.market_intelligence.urlopen")
    def test_fetch_uses_binance_1000_row_cap_for_999_closed_candles(self, mocked_urlopen, _):
        now_ms = 1_700_000_000_000
        rows = []
        base = now_ms - 1000 * 3_600_000
        for index in range(1000):
            open_time = base + index * 3_600_000
            close_time = open_time + 3_599_999 if index < 999 else now_ms + 3_600_000
            rows.append([open_time, "100", "101", "99", "100", "10", close_time])
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return json.dumps(rows).encode("utf-8")
        mocked_urlopen.return_value = Response()
        result = fetch_klines("BTCUSDT", "1h", 999)
        self.assertEqual(len(result), 999)
        request = mocked_urlopen.call_args.args[0]
        self.assertEqual(parse_qs(urlparse(request.full_url).query)["limit"], ["1000"])

    @patch("central.market_intelligence.time.time", return_value=1_700_000_000)
    @patch("central.market_intelligence.urlopen")
    def test_fetch_paginates_1500_closed_candles_without_gaps_or_duplicates(self, mocked_urlopen, _):
        now_ms = 1_700_000_000_000
        base = 1_500_000_000_000
        page1 = [
            [base + index * 3_600_000, "100", "101", "99", "100", "10",
             base + (index + 1) * 3_600_000 - 1]
            for index in range(1000)
        ]
        page1[-1][6] = now_ms + 1  # still-forming candle must be discarded
        page2 = [
            [base - (502 - index) * 3_600_000, "100", "101", "99", "100", "10",
             now_ms - 1]
            for index in range(502)
        ]

        class Response:
            def __init__(self, rows): self.rows = rows
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return json.dumps(self.rows).encode("utf-8")

        mocked_urlopen.side_effect = [Response(page1), Response(page2)]
        result = fetch_klines("BTCUSDT", "1h", 1500)
        self.assertEqual(len(result), 1500)
        open_times = [int(row[0]) for row in result]
        self.assertEqual(open_times, sorted(set(open_times)))
        self.assertTrue(all(int(row[6]) < now_ms for row in result))
        self.assertEqual(open_times[0], page2[1][0])
        self.assertEqual(mocked_urlopen.call_count, 2)
        first_request = mocked_urlopen.call_args_list[0].args[0]
        second_request = mocked_urlopen.call_args_list[1].args[0]
        self.assertEqual(parse_qs(urlparse(first_request.full_url).query)["limit"], ["1000"])
        second_query = parse_qs(urlparse(second_request.full_url).query)
        self.assertEqual(second_query["limit"], ["502"])
        self.assertEqual(second_query["endTime"], [str(base - 1)])

    @patch("central.market_intelligence.time.time", return_value=1_700_000_000)
    @patch("central.market_intelligence.urlopen")
    def test_fetch_rejects_incomplete_paginated_history(self, mocked_urlopen, _):
        now_ms = 1_700_000_000_000
        rows = [
            [index * 3_600_000 + 1, "100", "101", "99", "100", "10", now_ms - 1]
            for index in range(999)
        ]
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return json.dumps(rows).encode("utf-8")
        mocked_urlopen.return_value = Response()
        with self.assertRaises(MarketDataError):
            fetch_klines("BTCUSDT", "1h", 1500)

    @patch("central.market_intelligence.time.time", return_value=1_700_000_000)
    @patch("central.market_intelligence.urlopen")
    def test_fetch_rejects_gaps_in_closed_historical_candles(self, mocked_urlopen, _):
        now_ms = 1_700_000_000_000
        base = now_ms - 61 * 3_600_000
        rows = []
        for index in range(61):
            open_time = base + index * 3_600_000
            if index >= 30:
                open_time += 3_600_000
            rows.append([open_time, "100", "101", "99", "100", "10", open_time + 3_599_999])

        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return json.dumps(rows).encode("utf-8")

        mocked_urlopen.return_value = Response()
        with self.assertRaisesRegex(MarketDataError, "lacuna"):
            fetch_klines("BTCUSDT", "1h", 60)

    @patch("central.market_intelligence.time.time", return_value=1_700_000_000)
    @patch("central.market_intelligence.urlopen")
    def test_fetch_rejects_too_few_closed_candles(self, mocked_urlopen, _):
        rows = [[i, "100", "101", "99", "100", "10", 1_700_000_000_001] for i in range(61)]
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return json.dumps(rows).encode("utf-8")
        mocked_urlopen.return_value = Response()
        with self.assertRaises(MarketDataError):
            fetch_klines("BTCUSDT", "1h", 60)

    def test_rejects_non_finite_candle_prices(self):
        for invalid in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(invalid=invalid):
                candles = make_candles([100.0] * 60)
                candles[-1][4] = str(invalid)
                with self.assertRaises(ValueError):
                    analyze_klines("BTCUSDT", "1h", candles)

    def test_rejects_non_finite_candle_volume(self):
        for invalid in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(invalid=invalid):
                candles = make_candles([100.0] * 60)
                candles[-1][5] = str(invalid)
                with self.assertRaises(ValueError):
                    analyze_klines("BTCUSDT", "1h", candles)
                candles = make_candles([100.0] * 60)
                candles[-1][7] = str(invalid)
                with self.assertRaises(ValueError):
                    analyze_klines("BTCUSDT", "1h", candles)
                candles = make_candles([100.0] * 60)
                candles[-1][10] = str(invalid)
                with self.assertRaises(ValueError):
                    analyze_klines("BTCUSDT", "1h", candles)
        candles = make_candles([100.0] * 60)
        candles[-1][10] = "101"
        with self.assertRaisesRegex(ValueError, "excede o volume financeiro total"):
            analyze_klines("BTCUSDT", "1h", candles)


    def test_rejects_inconsistent_ohlc_ranges(self):
        candles = make_candles([100.0] * 60)
        candles[-1][2] = "99"
        with self.assertRaisesRegex(ValueError, "OHLC inconsistente"):
            analyze_klines("BTCUSDT", "1h", candles)

    def test_rejects_non_chronological_or_duplicate_candles(self):
        for left, right in ((10, 9), (10, 10)):
            with self.subTest(left=left, right=right):
                candles = make_candles([100.0] * 60)
                candles[20][0] = candles[19][0] + (right - left) * 3_600_000
                with self.assertRaisesRegex(ValueError, "ordem cronológica"):
                    analyze_klines("BTCUSDT", "1h", candles)

    def test_rejects_invalid_candle_time_range(self):
        candles = make_candles([100.0] * 60)
        candles[-1][6] = candles[-1][0]
        with self.assertRaisesRegex(ValueError, "horários"):
            analyze_klines("BTCUSDT", "1h", candles)

    def test_rejects_insufficient_candles(self):
        with self.assertRaises(ValueError):
            analyze_klines("BTCUSDT", "1h", make_candles([100] * 20))



    def test_rejects_candle_duration_that_does_not_match_interval(self):
        candles = make_candles([100.0] * 60)
        candles[-1][6] -= 1_000
        with self.assertRaisesRegex(ValueError, "Duração de candle"):
            analyze_klines("BTCUSDT", "1h", candles)

    def test_technical_evidence_reports_candle_gaps_without_fabricating_missing_bars(self):
        candles = make_candles([100.0] * 60)
        for row in candles[40:]:
            row[0] += 3_600_000
            row[6] += 3_600_000
        result = analyze_klines("BTCUSDT", "1h", candles)
        evidence = result["technical_evidence"]
        self.assertEqual(evidence["status"], "validated")
        self.assertEqual(evidence["continuity_status"], "gaps_detected")
        self.assertEqual(evidence["gap_count"], 1)
        self.assertEqual(evidence["gaps"][0]["missing_interval_estimate"], 1)
        self.assertEqual(len(result["chart_candles"]), 60)

    def test_price_action_reports_structure_and_closed_candles_for_chart(self):
        closes = [100 + (index % 8) * 0.5 + index * 0.1 for index in range(80)]
        candles = make_candles(closes)
        result = analyze_klines("BTCUSDT", "1h", candles)
        self.assertIn(result["price_action"]["structure"], {"altista", "baixista", "lateral_ou_transicao", "inconclusiva"})
        self.assertEqual(len(result["chart_candles"]), 80)
        self.assertEqual(result["chart_candles"][-1]["close"], float(candles[-1][4]))
        self.assertIn("method", result["price_action"])
        self.assertIn("classification_warning", result["price_action"])

    def test_price_action_requires_close_for_breakout(self):
        candles = make_candles([100.0] * 60)
        candles[-1][2] = "101"
        candles[-1][4] = "100"
        result = analyze_klines("BTCUSDT", "1h", candles)
        self.assertEqual(result["price_action"]["breakout"], "sem_rompimento_confirmado_no_fechamento")
        self.assertIsNone(result["price_action"]["breakout_volume_expansion_1_5x"])
        self.assertIsNone(result["price_action"]["breakout_volume_ratio_vs_prior20"])


    @patch("central.market_intelligence.urlopen")
    def test_fetches_and_validates_fresh_spot_24h_ticker_without_api_key(self, mocked):
        mocked.return_value = JsonResponse(spot_ticker_payload())
        result = fetch_spot_24h_ticker("btcusdt")
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["freshness_status"], "fresh")
        self.assertEqual(result["symbol"], "BTCUSDT")
        self.assertEqual(result["trade_count"], 4321)
        self.assertEqual(result["quote_volume"], 120500.25)
        self.assertEqual(result["volume_base"], 1200.5)
        request = mocked.call_args.args[0]
        self.assertIn("symbol=BTCUSDT", request.full_url)
        self.assertNotIn("X-mbx-apikey", [key for key, _ in request.header_items()])

    @patch("central.market_intelligence.urlopen")
    def test_marks_old_spot_24h_ticker_as_stale_without_discarding_fields(self, mocked):
        mocked.return_value = JsonResponse(spot_ticker_payload(close_offset_ms=300_000))
        result = fetch_spot_24h_ticker("BTCUSDT")
        self.assertEqual(result["status"], "stale")
        self.assertEqual(result["freshness_status"], "stale")
        self.assertGreaterEqual(result["age_seconds"], 300)
        self.assertEqual(result["quote_volume"], 120500.25)

    @patch("central.market_intelligence.urlopen")
    def test_rejects_spot_24h_ticker_symbol_mismatch(self, mocked):
        mocked.return_value = JsonResponse(spot_ticker_payload(symbol="ETHUSDT"))
        with self.assertRaisesRegex(MarketDataError, "símbolo divergente"):
            fetch_spot_24h_ticker("BTCUSDT")

    @patch("central.market_intelligence.urlopen")
    def test_rejects_invalid_spot_24h_ticker_volume_and_crossed_book(self, mocked):
        payload = spot_ticker_payload()
        payload["quoteVolume"] = "-1"
        mocked.return_value = JsonResponse(payload)
        with self.assertRaisesRegex(MarketDataError, "quoteVolume"):
            fetch_spot_24h_ticker("BTCUSDT")
        payload = spot_ticker_payload()
        payload["bidPrice"], payload["askPrice"] = "102", "101"
        mocked.return_value = JsonResponse(payload)
        with self.assertRaisesRegex(MarketDataError, "Bid/ask cruzado"):
            fetch_spot_24h_ticker("BTCUSDT")

if __name__ == "__main__":
    unittest.main()
