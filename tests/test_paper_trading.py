import unittest
from datetime import datetime, timezone

from central.paper_trading import open_paper_trade, close_paper_trade, evaluate_stop_target, resolve_automatic_exit_spread, summarize_paper_trades
from central.server import CentralStore


class PaperTradingTests(unittest.TestCase):
    def test_automatic_exit_spread_uses_near_trigger_snapshot_and_persists_provenance(self):
        trade = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 0, "slippage_bps": 0, "spread_bps": 20,
        })
        details = resolve_automatic_exit_spread({
            "spread_bps": 40,
            "observed_at": "2026-12-30T12:00:10+00:00",
            "observed_at_source": "local_receipt_time",
        }, "2026-12-30T12:00:00+00:00")
        closed = close_paper_trade(trade, 110, **details)
        self.assertEqual(closed["exit_spread_bps"], 40)
        self.assertIn("automatic monitor", closed["exit_spread_source"])
        self.assertEqual(closed["exit_spread_observed_at"], "2026-12-30T12:00:10+00:00")
        self.assertEqual(closed["exit_spread_observed_at_source"], "local_receipt_time")
        self.assertEqual(closed["exit_spread_lag_seconds"], 10)

    def test_automatic_exit_spread_falls_back_when_snapshot_is_late(self):
        trade = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 0, "slippage_bps": 0, "spread_bps": 20,
        })
        details = resolve_automatic_exit_spread({
            "spread_bps": 40,
            "observed_at": "2026-12-30T12:00:31+00:00",
            "observed_at_source": "local_receipt_time",
        }, "2026-12-30T12:00:00+00:00")
        closed = close_paper_trade(trade, 110, **details)
        self.assertEqual(closed["exit_spread_bps"], 20)
        self.assertEqual(
            closed["exit_spread_source"],
            "entry_spread_fallback_snapshot_outside_trigger_window",
        )
        self.assertEqual(closed["exit_spread_lag_seconds"], 31)
        self.assertEqual(closed["exit_spread_observed_at_source"], "local_receipt_time")

    def test_automatic_exit_spread_falls_back_when_order_book_is_unavailable(self):
        details = resolve_automatic_exit_spread(None, "2026-12-30T12:00:00+00:00")
        self.assertIsNone(details["exit_spread_bps"])
        self.assertEqual(
            details["exit_spread_source"],
            "entry_spread_fallback_order_book_unavailable",
        )
        self.assertIsNone(details["exit_spread_lag_seconds"])

    def test_open_and_close_trade_after_fees(self):
        trade = open_paper_trade({"symbol":"BTCUSDT","entry_price":100,"quantity":2,"fee_bps":10})
        closed = close_paper_trade(trade, 110)
        self.assertEqual(closed["status"], "closed")
        self.assertAlmostEqual(closed["gross_pnl"], 20)
        self.assertAlmostEqual(closed["net_pnl"], 19.58)

    def test_manual_exit_spread_overrides_entry_assumption_and_is_audited(self):
        trade = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 0, "slippage_bps": 0, "spread_bps": 20,
        })
        closed = close_paper_trade(
            trade, 110,
            exit_spread_bps=40,
            exit_spread_source="Binance Spot public order book at manual close",
            exit_spread_observed_at="2026-12-30T02:00:00Z",
        )
        self.assertAlmostEqual(closed["entry_spread_bps"], 20)
        self.assertAlmostEqual(closed["exit_spread_bps"], 40)
        self.assertAlmostEqual(closed["exit_price"], 109.78)
        self.assertEqual(
            closed["exit_spread_source"],
            "Binance Spot public order book at manual close",
        )
        self.assertEqual(closed["exit_spread_observed_at"], "2026-12-30T02:00:00+00:00")

    def test_automatic_exit_falls_back_to_entry_spread_when_no_exit_quote_exists(self):
        trade = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 0, "slippage_bps": 0, "spread_bps": 20,
        })
        closed = close_paper_trade(trade, 110)
        self.assertAlmostEqual(closed["entry_spread_bps"], 20)
        self.assertAlmostEqual(closed["exit_spread_bps"], 20)
        self.assertEqual(closed["exit_spread_source"], "entry_spread_fallback")

    def test_rejects_invalid_open(self):
        with self.assertRaises(ValueError):
            open_paper_trade({"symbol":"BTCUSDT","entry_price":0,"quantity":1})

    def test_rejects_double_close(self):
        trade = close_paper_trade(open_paper_trade({"symbol":"BTCUSDT","entry_price":100,"quantity":1}), 105)
        with self.assertRaises(ValueError):
            close_paper_trade(trade, 110)

    def test_paper_trade_store_persists_separately(self):
        store = CentralStore(":memory:")
        trade = open_paper_trade({"symbol":"ETHUSDT","entry_price":2000,"quantity":0.1})
        saved = store.create_paper_trade(trade)
        loaded = store.list_paper_trades()
        self.assertEqual(loaded[0]["id"], saved["id"])
        closed = close_paper_trade(loaded[0], 2100)
        updated = store.update_paper_trade(saved["id"], closed)
        self.assertEqual(updated["status"], "closed")
        self.assertEqual(store.list_paper_trades()[0]["status"], "closed")

    def test_summary_counts_only_closed_results(self):
        opened = open_paper_trade({"symbol":"BTCUSDT","entry_price":100,"quantity":1})
        closed = close_paper_trade(opened, 105)
        result = summarize_paper_trades([opened, closed])
        self.assertEqual(result["open"], 1)
        self.assertEqual(result["closed"], 1)

    def test_evidence_risk_and_slippage_are_recorded(self):
        trade = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 2,
            "fee_bps": 10, "slippage_bps": 10,
            "source": "Binance Spot klines", "observed_at": "2026-12-27T12:00:00Z",
            "interval": "1h", "thesis": "Tendência e volume confirmam a hipótese.",
            "invalidation": "Perda do suporte de referência.",
            "stop_price": 95, "target_price": 115,
        })
        self.assertAlmostEqual(trade["entry_price"], 100.1)
        self.assertAlmostEqual(trade["risk_amount"], 10.78001)
        self.assertEqual(trade["source"], "Binance Spot klines")
        self.assertEqual(trade["interval"], "1h")

    def test_rejects_spread_that_erases_net_target_distance(self):
        with self.assertRaises(ValueError):
            open_paper_trade({
                "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
                "fee_bps": 0, "slippage_bps": 0, "spread_bps": 1000,
                "stop_price": 95, "target_price": 100.5,
            })

    def test_close_rejects_corrupted_spread_assumption(self):
        trade = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "spread_bps": 10,
        })
        trade["spread_bps"] = -1
        with self.assertRaises(ValueError):
            close_paper_trade(trade, 105)

    def test_quoted_spread_is_applied_on_both_sides(self):
        baseline = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 0, "slippage_bps": 0,
        })
        spread_trade = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 0, "slippage_bps": 0, "spread_bps": 20,
        })
        self.assertAlmostEqual(spread_trade["entry_price"], 100.1)
        self.assertEqual(spread_trade["spread_bps"], 20)
        baseline_closed = close_paper_trade(baseline, 110)
        spread_closed = close_paper_trade(spread_trade, 110)
        self.assertAlmostEqual(spread_closed["exit_price"], 109.89)
        self.assertLess(spread_closed["net_pnl"], baseline_closed["net_pnl"])

    def test_stop_and_target_must_match_long_direction(self):
        with self.assertRaises(ValueError):
            open_paper_trade({
                "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
                "stop_price": 105, "target_price": 110,
            })

    def test_timezone_is_required_for_market_evidence(self):
        with self.assertRaises(ValueError):
            open_paper_trade({
                "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
                "observed_at": "2026-12-27T12:00:00",
            })

    def test_exit_slippage_and_r_multiple_are_included(self):
        trade = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 10, "slippage_bps": 10, "stop_price": 95,
            "target_price": 110,
        })
        closed = close_paper_trade(
            trade, 110, "Binance Spot klines", "2026-12-27T13:00:00Z"
        )
        self.assertAlmostEqual(closed["exit_price"], 109.89)
        self.assertIsNotNone(closed["r_multiple"])
        self.assertEqual(closed["exit_source"], "Binance Spot klines")

    def test_summary_reports_profit_factor_drawdown_and_expectancy(self):
        first = open_paper_trade({"symbol": "BTCUSDT", "entry_price": 100, "quantity": 1})
        second = open_paper_trade({"symbol": "ETHUSDT", "entry_price": 100, "quantity": 1})
        win = close_paper_trade(first, 110)
        loss = close_paper_trade(second, 95)
        win["closed_at"] = "2026-12-27T12:00:00+00:00"
        loss["closed_at"] = "2026-12-27T13:00:00+00:00"
        summary = summarize_paper_trades([loss, win])
        self.assertAlmostEqual(summary["profit_factor"], 9.79 / 5.195, places=5)
        self.assertAlmostEqual(summary["max_drawdown"], 5.195)
        self.assertAlmostEqual(summary["expectancy_per_trade"], (9.79 - 5.195) / 2)

    def test_monitor_triggers_stop_on_closed_candle(self):
        opened = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "observed_at": "2026-12-27T12:00:00Z", "interval": "1h",
            "stop_price": 95, "target_price": 110,
        })
        start = int(datetime(2026, 12, 27, 12, tzinfo=timezone.utc).timestamp() * 1000)
        candle = [start, "100", "104", "94", "98", "10", start + 3_599_999]
        result = evaluate_stop_target(opened, [candle])
        self.assertEqual(result["status"], "triggered")
        self.assertEqual(result["exit_reason"], "stop_loss")
        self.assertEqual(result["exit_price"], 95)

    def test_monitor_triggers_target_and_records_reason(self):
        opened = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "observed_at": "2026-12-27T12:00:00Z", "interval": "1h",
            "stop_price": 95, "target_price": 110,
        })
        start = int(datetime(2026, 12, 27, 12, tzinfo=timezone.utc).timestamp() * 1000)
        candle = [start, "100", "112", "99", "111", "10", start + 3_599_999]
        result = evaluate_stop_target(opened, [candle])
        closed = close_paper_trade(
            opened, result["exit_price"], "Binance Spot", result["exit_observed_at"],
            result["exit_reason"], result["trigger_candle"],
        )
        self.assertEqual(closed["exit_reason"], "take_profit")
        self.assertEqual(closed["exit_price"], 110)
        self.assertEqual(closed["trigger_candle"]["high"], 112)

    def test_monitor_assumes_stop_first_when_both_levels_hit_same_candle(self):
        opened = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "observed_at": "2026-12-27T12:00:00Z", "interval": "1h",
            "stop_price": 95, "target_price": 110,
        })
        start = int(datetime(2026, 12, 27, 12, tzinfo=timezone.utc).timestamp() * 1000)
        candle = [start, "100", "112", "94", "105", "10", start + 3_599_999]
        result = evaluate_stop_target(opened, [candle])
        self.assertEqual(result["exit_reason"], "stop_loss")

    def test_monitor_ignores_candles_that_closed_before_entry(self):
        opened = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "observed_at": "2026-12-27T13:00:00Z", "interval": "1h",
            "stop_price": 95, "target_price": 110,
        })
        start = int(datetime(2026, 12, 27, 12, tzinfo=timezone.utc).timestamp() * 1000)
        candle = [start, "100", "112", "94", "105", "10", start + 3_599_999]
        result = evaluate_stop_target(opened, [candle])
        self.assertEqual(result["status"], "no_trigger")
        self.assertEqual(result["checked_candles"], 0)

    def test_monitor_flags_entry_older_than_available_history(self):
        opened = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "observed_at": "2026-12-27T10:00:00Z", "interval": "1h",
            "stop_price": 95, "target_price": 110,
        })
        start = int(datetime(2026, 12, 27, 12, tzinfo=timezone.utc).timestamp() * 1000)
        candle = [start, "100", "104", "99", "101", "10", start + 3_599_999]
        result = evaluate_stop_target(opened, [candle])
        self.assertEqual(result["status"], "data_gap")

    def test_monitor_close_update_is_idempotent_against_stale_snapshot(self):
        store = CentralStore(":memory:")
        opened = open_paper_trade({"symbol": "BTCUSDT", "entry_price": 100, "quantity": 1})
        saved = store.create_paper_trade(opened)
        stale = store.list_paper_trades()[0]
        closed = close_paper_trade(stale, 105, "Binance Spot", "2026-12-27T13:00:00Z", "take_profit")
        first = store.update_paper_trade_if_unchanged(saved["id"], stale, closed)
        second = store.update_paper_trade_if_unchanged(saved["id"], stale, closed)
        self.assertEqual(first["status"], "closed")
        self.assertIsNone(second)

    def test_monitor_ignores_entry_candle_that_started_before_position_was_saved(self):
        opened = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "observed_at": "2026-12-27T12:30:00Z", "interval": "1h",
            "stop_price": 95, "target_price": 110,
        })
        start = int(datetime(2026, 12, 27, 12, tzinfo=timezone.utc).timestamp() * 1000)
        candle = [start, "100", "112", "94", "105", "10", start + 3_599_999]
        result = evaluate_stop_target(opened, [candle])
        self.assertEqual(result["status"], "no_trigger")
        self.assertEqual(result["checked_candles"], 0)


    def test_approved_proposal_is_consumed_atomically_with_linked_paper_trade(self):
        store = CentralStore(":memory:")
        proposal = {
            "kind": "trade_proposal", "symbol": "BTCUSDT", "interval": "1h",
            "market_data_source": "Binance Spot", "payload_hash": "a" * 64,
            "trade_plan": {"direction": "long"},
            "status": "pending", "expires_at": "2026-12-29T23:59:59+00:00",
        }
        saved = store.create_trade_proposal(proposal)
        approved = store.decide_trade_proposal(saved["id"], {
            "status": "approved_pending_simulation_sizing", "decided_by": "CEO",
        })
        self.assertEqual(approved["status"], "approved_pending_simulation_sizing")
        trade = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "stop_price": 95, "target_price": 110,
            "origin": "approved_proposal", "proposal_id": saved["id"],
            "proposal_hash": "a" * 64,
        })
        created = store.create_paper_trade_from_approved_proposal(saved["id"], "a" * 64, trade)
        self.assertIsNotNone(created)
        self.assertEqual(created["proposal_id"], saved["id"])
        self.assertEqual(store.get_trade_proposal(saved["id"])["status"], "consumed_simulation")
        self.assertEqual(store.get_trade_proposal(saved["id"])["consumed_trade_id"], created["id"])
        self.assertEqual(store.list_paper_trades()[0]["proposal_hash"], "a" * 64)
        self.assertIsNone(store.create_paper_trade_from_approved_proposal(saved["id"], "a" * 64, trade))
        events = store.audit_events(newest_first=True)
        self.assertIn("trade_proposal_consumed_simulation", [event["event"] for event in events])

    def test_approved_proposal_rejects_hash_mismatch_without_creating_trade(self):
        store = CentralStore(":memory:")
        saved = store.create_trade_proposal({
            "kind": "trade_proposal", "symbol": "BTCUSDT", "interval": "1h",
            "market_data_source": "Binance Spot", "payload_hash": "b" * 64,
            "trade_plan": {"direction": "long"}, "status": "pending",
        })
        store.decide_trade_proposal(saved["id"], {
            "status": "approved_pending_simulation_sizing", "decided_by": "CEO",
        })
        trade = open_paper_trade({"symbol": "BTCUSDT", "entry_price": 100, "quantity": 1})
        self.assertIsNone(store.create_paper_trade_from_approved_proposal(saved["id"], "c" * 64, trade))
        self.assertEqual(store.list_paper_trades(), [])
        self.assertEqual(store.get_trade_proposal(saved["id"])["status"], "approved_pending_simulation_sizing")

if __name__ == "__main__":
    unittest.main()
