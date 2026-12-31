import unittest

from central.analysis_workflow import build_integrated_report


class IntegratedWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = {
            "symbol": "BTCUSDT", "market": "Binance Spot", "interval": "1h",
            "source": "Binance public market-data API",
            "observed_at": "2026-12-27T12:00:00+00:00",
            "price": 100.0, "bias": "altista",
            "indicators": {
                "sma20": 98.0, "sma50": 95.0, "rsi14": 62.0,
                "volume_vs_avg20": 1.7, "average_volume20": 100.0,
                "volume_sma5_vs_avg20": 1.2, "taker_buy_ratio_20": 0.55,
                "taker_buy_quote_ratio_20": 0.56,
            },
            "volume_evidence": {"status": "available", "volume_type": "exchange_reported"},
            "technical_evidence": {
                "status": "validated", "sample_size": 100,
                "ohlc_validation": "passed", "chronological_order": "strictly_increasing",
                "timestamp_validation": "passed",
                "limitations": [],
            },
            "levels": {"support_20": 90.0, "resistance_20": 105.0},
        }

    def test_returns_seven_distinct_review_roles(self):
        report = build_integrated_report(self.snapshot)
        self.assertEqual(len(report["roles"]), 7)
        self.assertEqual(report["roles"][2]["agent"], "Analista Técnico")
        self.assertEqual(report["roles"][3]["agent"], "Volume e Liquidez")

    def test_does_not_claim_probability_or_enable_execution(self):
        decision = build_integrated_report(self.snapshot)["decision"]
        self.assertIsNone(decision["probability"])
        self.assertEqual(decision["order_execution"], "disabled")
        self.assertEqual(decision["stance"], "sem_sinal_operacional")

    def test_marks_missing_macro_and_order_book_data(self):
        report = build_integrated_report(self.snapshot)
        self.assertEqual(report["roles"][1]["status"], "dados insuficientes")
        self.assertEqual(report["roles"][3]["status"], "parcial")
        self.assertIn("Livro de ofertas", report["roles"][3]["finding"])
        no_volume_or_book = dict(self.snapshot)
        no_volume_or_book["volume_evidence"] = {"status": "unavailable"}
        no_volume_or_book["liquidity_status"] = "unavailable"
        self.assertEqual(
            build_integrated_report(no_volume_or_book)["roles"][3]["status"],
            "dados insuficientes",
        )

    def test_reports_official_macro_values_when_available(self):
        snapshot = dict(self.snapshot)
        snapshot["macro"] = {
            "indicators": {
                "selic_meta": {"status": "available", "latest": {"value": 15.0, "date": "21/12/2026"}, "unit": "% ao ano"},
                "usd_brl": {"status": "available", "latest": {"value": 5.2, "date": "21/12/2026"}, "unit": "BRL por USD"},
            },
            "limitations": ["Dados diários, não intradiários."],
        }
        role = build_integrated_report(snapshot)["roles"][1]
        self.assertEqual(role["status"], "concluído")
        self.assertIn("15.0", role["finding"] + " ".join(role["evidence"]))
        self.assertIn("5.2", " ".join(role["evidence"]))

    def test_reports_official_news_when_macro_series_unavailable(self):
        snapshot = dict(self.snapshot)
        snapshot["official_news"] = {
            "available_sources": 2,
            "items": [{"title": "Fed update"}, {"title": "ECB update"}],
        }
        role = build_integrated_report(snapshot)["roles"][1]
        self.assertEqual(role["status"], "parcial")
        self.assertIn("2 item(ns)", " ".join(role["evidence"]))

    def test_reports_calendar_context_even_without_upcoming_events(self):
        snapshot = dict(self.snapshot)
        snapshot["economic_calendar"] = {
            "events": [],
            "sources": [{"name": "Copom", "status": "available"}, {"name": "FOMC", "status": "available"}],
        }
        role = build_integrated_report(snapshot)["roles"][1]
        self.assertEqual(role["status"], "concluído")
        self.assertIn("Calendário macro: 0 evento(s)", " ".join(role["evidence"]))
    def test_invalid_technical_or_liquidity_evidence_is_not_marked_complete(self):
        snapshot = dict(self.snapshot)
        snapshot["technical_evidence"] = {"status": "validated", "sample_size": 10}
        snapshot["liquidity_status"] = "available"
        snapshot["liquidity"] = {
            "spread_bps": float("nan"), "best_bid": 99.0, "best_ask": 101.0,
            "bid_depth_quote_1pct": 1000.0, "ask_depth_quote_1pct": 1000.0,
            "depth_imbalance": 0.0,
        }
        roles = build_integrated_report(snapshot)["roles"]
        self.assertEqual(roles[2]["status"], "dados insuficientes")
        self.assertEqual(roles[3]["status"], "parcial")

    def test_partial_order_book_fields_do_not_crash_or_claim_completion(self):
        snapshot = dict(self.snapshot)
        snapshot["liquidity_status"] = "partial"
        snapshot["liquidity"] = {"spread_bps": 2.5}
        role = build_integrated_report(snapshot)["roles"][3]
        self.assertEqual(role["status"], "parcial")
        self.assertIn("2.5", role["finding"])
        self.assertTrue(any("n/d" in item for item in role["evidence"]))


    def test_reports_order_book_spread_and_depth_when_available(self):
        snapshot = dict(self.snapshot)
        snapshot["liquidity_status"] = "available"
        snapshot["liquidity"] = {
            "spread_bps": 2.5, "depth_side_bias": "maior profundidade compradora",
            "best_bid": 99.9, "best_ask": 100.1,
            "bid_depth_quote_1pct": 1000, "ask_depth_quote_1pct": 800,
            "depth_imbalance": 0.1111,
            "limitations": ["Fotografia momentânea do livro."],
        }
        role = build_integrated_report(snapshot)["roles"][3]
        self.assertEqual(role["status"], "concluído")
        self.assertIn("2.5000", role["finding"])
        self.assertTrue(any("Profundidade nocional" in item for item in role["evidence"]))
        self.assertTrue(any("taker-buy" in item.lower() for item in role["evidence"]))
        self.assertTrue(any("volume cotado" in item.lower() for item in role["evidence"]))


    def test_reports_spot_24h_ticker_volume_and_freshness_as_separate_evidence(self):
        snapshot = dict(self.snapshot)
        snapshot["spot_24h_ticker"] = {
            "status": "available", "price_change_pct": 1.25,
            "volume_base": 1200.5, "quote_volume": 120500.25,
            "trade_count": 4321, "low_price": 95.0, "high_price": 105.0,
            "age_seconds": 4.0, "last_price_vs_closed_candle_pct": 0.8,
        }
        role = build_integrated_report(snapshot)["roles"][3]
        evidence = " ".join(role["evidence"])
        self.assertIn("Ticker Spot 24h (available)", evidence)
        self.assertIn("120500.25", evidence)
        self.assertIn("4321", evidence)
        self.assertIn("0.8%", evidence)

    def test_marks_stale_spot_24h_ticker_as_stale_evidence(self):
        snapshot = dict(self.snapshot)
        snapshot["spot_24h_ticker"] = {
            "status": "stale", "price_change_pct": -2.0,
            "volume_base": 100.0, "quote_volume": 10000.0,
            "trade_count": 100, "low_price": 90.0, "high_price": 110.0,
            "age_seconds": 300.0, "last_price_vs_closed_candle_pct": -1.0,
        }
        role = build_integrated_report(snapshot)["roles"][3]
        self.assertIn("Ticker Spot 24h (stale)", " ".join(role["evidence"]))

if __name__ == "__main__":
    unittest.main()
