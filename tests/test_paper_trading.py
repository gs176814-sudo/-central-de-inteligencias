import unittest

from central.paper_trading import open_paper_trade, close_paper_trade, summarize_paper_trades
from central.server import CentralStore


class PaperTradingTests(unittest.TestCase):
    def test_open_and_close_trade_after_fees(self):
        trade = open_paper_trade({"symbol":"BTCUSDT","entry_price":100,"quantity":2,"fee_bps":10})
        closed = close_paper_trade(trade, 110)
        self.assertEqual(closed["status"], "closed")
        self.assertAlmostEqual(closed["gross_pnl"], 20)
        self.assertAlmostEqual(closed["net_pnl"], 19.58)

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


if __name__ == "__main__":
    unittest.main()
