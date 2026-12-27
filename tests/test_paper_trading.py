import unittest

from central.paper_trading import open_paper_trade, close_paper_trade, summarize_paper_trades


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

    def test_summary_counts_only_closed_results(self):
        opened = open_paper_trade({"symbol":"BTCUSDT","entry_price":100,"quantity":1})
        closed = close_paper_trade(opened, 105)
        result = summarize_paper_trades([opened, closed])
        self.assertEqual(result["open"], 1)
        self.assertEqual(result["closed"], 1)


if __name__ == "__main__":
    unittest.main()
