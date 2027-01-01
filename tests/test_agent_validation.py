import unittest
from datetime import datetime, timedelta, timezone

from central.agent_validation import (
    analyze_price_action, parse_reviewer_gate, parse_synthesis_gate, validate_market_snapshot,
)


def valid_snapshot(now=None):
    now = now or datetime.now(timezone.utc)
    closes = [100.0 + i * 0.1 for i in range(60)]
    highs = [x + 1.0 for x in closes[-20:]]
    lows = [x - 1.0 for x in closes[-20:]]
    volumes = [10.0] * 20
    sma20 = sum(closes[-20:]) / 20
    sma50 = sum(closes[-50:]) / 50
    return {
        "symbol": "BTCUSDT", "interval": "1h", "price": closes[-1],
        "volume": 10.0, "bias": "neutro",
        "observed_at": now.isoformat(),
        "last_candle_close_time": (now - timedelta(seconds=30)).isoformat(),
        "indicators": {"sma20": round(sma20, 8), "sma50": round(sma50, 8),
                       "rsi14": 100.0, "volume_vs_avg20": 1.0},
        "levels": {"resistance_20": max(highs), "support_20": min(lows)},
        "calculation_audit": {
            "candle_count": 60, "rsi14_close_values": closes,
            "sma20_close_values": closes[-20:], "sma50_close_values": closes[-50:],
            "levels_20_high_values": highs, "levels_20_low_values": lows,
            "volume_20_values": volumes,
        },
        "liquidity": {
            "best_bid": 99.9, "best_ask": 100.1, "mid_price": 100.0,
            "spread_bps": 20.0, "bid_depth_quote_1pct": 1000.0,
            "ask_depth_quote_1pct": 900.0, "depth_imbalance": 0.0526,
            "depth_side_bias": "profundidade relativamente equilibrada",
        },
        "macro": {"indicators": {}},
        "official_news": {"items": []},
    }


class AgentValidationTests(unittest.TestCase):
    def test_price_action_detects_bullish_engulfing_and_trend(self):
        candles = []
        for index in range(18):
            base = 100 + index * 0.2
            candles.append({"open": base, "high": base + 0.4, "low": base - 0.2,
                            "close": base + 0.2, "volume": 10})
        candles.extend([
            {"open": 104.0, "high": 104.2, "low": 102.8, "close": 103.0, "volume": 12},
            {"open": 102.7, "high": 104.3, "low": 102.5, "close": 104.1, "volume": 15},
        ])
        result = analyze_price_action(candles)
        self.assertEqual(result["status"], "computed")
        self.assertIn("engolfo_de_alta", result["last_candle_patterns"])
        self.assertIn(result["trend"], {"altista", "lateral", "baixista"})
        self.assertGreater(result["resistance_zone"], result["support_zone"])


    def test_price_action_clusters_confirmed_swing_pivots(self):
        candles = []
        # Repeated swing lows around 98 and swing highs around 102.
        values = [
            (100, 101, 99.5, 100), (100, 101, 99.2, 100), (100, 101, 99.3, 100),
            (100, 101, 98.0, 99), (99, 101, 99.3, 100), (100, 101, 99.5, 100),
            (100, 101, 99.4, 100), (100, 101, 99.2, 100), (100, 101, 98.05, 99),
            (99, 101, 99.4, 100), (100, 101, 99.5, 100), (100, 101, 99.2, 100),
            (100, 101, 99.5, 100), (100, 101, 99.4, 100), (100, 101, 99.3, 100),
        ]
        for open_, high, low, close in values:
            candles.append({"open": open_, "high": high, "low": low, "close": close, "volume": 10})
        result = analyze_price_action(candles)
        zones = result["support_resistance_zones"]
        self.assertEqual(zones["method"], "confirmed-two-sided-swing-pivots-clustered-within-0.35pct")
        self.assertIsNotNone(zones["support"])
        self.assertGreaterEqual(zones["support"]["pivot_touches"], 2)
        self.assertLessEqual(zones["support"]["low"], zones["support"]["center"])
        self.assertGreaterEqual(zones["support"]["high"], zones["support"]["center"])

    def test_pivot_zones_do_not_invent_levels_without_confirmed_pivots(self):
        candles = [{"open": 100+i, "high": 101+i, "low": 99+i, "close": 100.5+i} for i in range(8)]
        result = analyze_price_action(candles)
        self.assertEqual(result["support_resistance_zones"]["support"], None)
        self.assertEqual(result["support_resistance_zones"]["resistance"], None)

    def test_price_action_reports_insufficient_ohlc_instead_of_inventing_patterns(self):
        result = analyze_price_action([{"close": 100.0}, {"close": 101.0}])
        self.assertEqual(result["status"], "insufficient_ohlc")
        self.assertNotIn("last_candle_patterns", result)

    def test_valid_snapshot_passes_all_deterministic_checks(self):
        result = validate_market_snapshot(valid_snapshot())
        self.assertEqual(result["status"], "passed")
        self.assertTrue(result["can_propose"])
        self.assertEqual(result["checks_failed"], 0)

    def test_rejects_audit_windows_that_do_not_match_full_close_history(self):
        snapshot = valid_snapshot()
        snapshot["calculation_audit"]["sma20_close_values"][0] += 0.5
        result = validate_market_snapshot(snapshot)
        self.assertEqual(result["status"], "failed")
        self.assertIn("sma20_audit_window", result["critical_failures"])

    def test_rejects_tampered_sma_and_rsi(self):
        snapshot = valid_snapshot()
        snapshot["indicators"]["sma20"] += 5
        snapshot["indicators"]["rsi14"] = 42.0
        result = validate_market_snapshot(snapshot)
        self.assertEqual(result["status"], "failed")
        self.assertIn("sma20", result["critical_failures"])
        self.assertIn("rsi14", result["critical_failures"])

    def test_rejects_inconsistent_spread_and_depth(self):
        snapshot = valid_snapshot()
        snapshot["liquidity"]["spread_bps"] = 0.2
        snapshot["liquidity"]["depth_imbalance"] = 0.8
        result = validate_market_snapshot(snapshot)
        self.assertEqual(result["status"], "failed")
        self.assertIn("liquidity_spread", result["critical_failures"])
        self.assertIn("depth_imbalance", result["critical_failures"])

    def test_rejects_stale_snapshot(self):
        now = datetime.now(timezone.utc)
        snapshot = valid_snapshot(now)
        snapshot["observed_at"] = (now - timedelta(minutes=6)).isoformat()
        result = validate_market_snapshot(snapshot, now=now)
        self.assertEqual(result["status"], "failed")
        self.assertIn("observation_freshness", result["critical_failures"])

    def test_future_macro_data_fails_closed(self):
        now = datetime.now(timezone.utc)
        snapshot = valid_snapshot(now)
        snapshot["macro"]["indicators"] = {
            "selic_meta": {"status": "available", "latest": {"date": (now + timedelta(days=1)).date().isoformat()}}
        }
        result = validate_market_snapshot(snapshot, now=now)
        self.assertEqual(result["status"], "failed")
        self.assertIn("source_temporal_integrity", result["critical_failures"])

    def test_missing_optional_audit_or_order_book_is_disclosed_but_not_automatic_block(self):
        snapshot = valid_snapshot()
        snapshot.pop("calculation_audit")
        snapshot.pop("liquidity")
        result = validate_market_snapshot(snapshot)
        self.assertEqual(result["status"], "passed_with_gaps")
        self.assertTrue(result["can_propose"])
        self.assertGreater(result["checks_inconclusive"], 0)

    def test_reviewer_gate_requires_explicit_clear_json(self):
        clear = parse_reviewer_gate('{"status":"clear","issues":[],"verified_facts":["spread recalculado"]}')
        self.assertEqual(clear["status"], "clear")
        self.assertEqual(clear["verified_facts"], ["spread recalculado"])
        self.assertEqual(parse_reviewer_gate("Sem problemas aparentes.")["status"], "blocked")
        blocked = parse_reviewer_gate('{"status":"review_required","issues":["spread incorreto"]}')
        self.assertEqual(blocked["status"], "blocked")
        self.assertEqual(blocked["issues"], ["spread incorreto"])
        malformed = parse_reviewer_gate('{"status":"clear","issues":[{"hidden":"issue"}]}')
        self.assertEqual(malformed["status"], "blocked")
        missing_sections = parse_synthesis_gate('{"status":"consistent","divergences":[],"unavailable_agents":[]}')
        self.assertEqual(missing_sections["status"], "blocked")
        missing_facts = parse_reviewer_gate('{"status":"clear","issues":[]}')
        self.assertEqual(missing_facts["status"], "blocked")

    def test_synthesis_gate_blocks_unresolved_divergence(self):
        clear = parse_synthesis_gate('{"status":"consistent","divergences":[],"unavailable_agents":[],"convergences":["tendência alinhada"],"limitations":["spread momentâneo"]}')
        self.assertEqual(clear["status"], "clear")
        self.assertEqual(clear["convergences"], ["tendência alinhada"])
        self.assertEqual(clear["limitations"], ["spread momentâneo"])
        blocked = parse_synthesis_gate('{"status":"material_divergence","divergences":["RSI diverge"],"unavailable_agents":["Volume e Liquidez"]}')
        self.assertEqual(blocked["status"], "blocked")
        self.assertEqual(blocked["divergences"], ["RSI diverge"])
        self.assertEqual(blocked["unavailable_agents"], ["Volume e Liquidez"])
        malformed = parse_synthesis_gate('{"status":"consistent","divergences":[{"hidden":"divergence"}],"unavailable_agents":[]}')
        self.assertEqual(malformed["status"], "blocked")
