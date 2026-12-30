import unittest

from central.backtesting import run_sma_backtest


def make_candles(closes):
    rows = []
    for i, close in enumerate(closes):
        rows.append([i * 60000, close, close * 1.01, close * 0.99, close, 10, i * 60000 + 59999])
    return rows


class BacktestTests(unittest.TestCase):
    def test_flat_series_has_no_trades_and_no_return(self):
        result = run_sma_backtest(make_candles([100.0] * 80))
        self.assertEqual(result["trades"], 0)
        self.assertAlmostEqual(result["net_return_pct"], 0.0)

    def test_rising_market_enters_without_lookahead(self):
        closes = [100 + i for i in range(100)]
        result = run_sma_backtest(make_candles(closes), fee_bps=0, slippage_bps=0)
        self.assertGreater(result["trades"], 0)
        self.assertGreater(result["net_return_pct"], 0)
        self.assertIn("abertura do candle seguinte", result["execution_model"])
        # Strategy and benchmark must start at the same first executable candle.
        expected_benchmark = (closes[-1] / closes[51] - 1) * 100
        self.assertAlmostEqual(result["buy_hold_return_pct"], expected_benchmark, places=5)
        self.assertEqual(result["benchmark_start_time_ms"], 51 * 60000)

    def test_rejects_invalid_costs_and_prices(self):
        with self.assertRaises(ValueError):
            run_sma_backtest(make_candles([100.0] * 80), fee_bps=200)
        candles = make_candles([100.0] * 80)
        candles[10][4] = -1
        with self.assertRaises(ValueError):
            run_sma_backtest(candles)


    def test_final_liquidation_costs_are_included_in_drawdown_and_equity_curve(self):
        closes = [100 + i for i in range(100)]
        result = run_sma_backtest(make_candles(closes), fee_bps=10, slippage_bps=5)
        self.assertGreater(result["trades"], 0)
        self.assertAlmostEqual(result["equity_curve"][-1]["equity"], result["final_equity"], places=7)
        self.assertEqual(result["equity_curve"][-2]["time_ms"], result["equity_curve"][-1]["time_ms"])
        self.assertGreater(result["equity_curve"][-2]["equity"], result["equity_curve"][-1]["equity"])
        self.assertEqual(result["equity_curve"][-1]["phase"], "realized_after_final_liquidation")
        peak = result["initial_capital"]
        expected_drawdown = 0.0
        for point in result["equity_curve"]:
            peak = max(peak, point["equity"])
            if peak > 0:
                expected_drawdown = max(expected_drawdown, (peak - point["equity"]) / peak * 100)
        self.assertAlmostEqual(result["max_drawdown_pct"], round(expected_drawdown, 6), places=6)
        self.assertGreater(result["max_drawdown_pct"], 0)

    def test_returns_complete_equity_curve_for_drawdown_audit(self):
        closes = [100 + i for i in range(500)]
        result = run_sma_backtest(make_candles(closes), fee_bps=10, slippage_bps=5)
        self.assertGreater(len(result["equity_curve"]), 200)
        self.assertEqual(result["equity_curve"][-1]["equity"], result["final_equity"])
        peak = result["initial_capital"]
        expected_drawdown = 0.0
        for point in result["equity_curve"]:
            peak = max(peak, point["equity"])
            if peak > 0:
                expected_drawdown = max(expected_drawdown, (peak - point["equity"]) / peak * 100)
        self.assertAlmostEqual(result["max_drawdown_pct"], round(expected_drawdown, 6), places=6)

    def test_spread_reduces_net_return_and_is_reported(self):
        closes = [100 + i for i in range(80)]
        baseline = run_sma_backtest(make_candles(closes), fee_bps=0, slippage_bps=0, spread_bps=0)
        spread = run_sma_backtest(make_candles(closes), fee_bps=0, slippage_bps=0, spread_bps=20)
        self.assertEqual(spread["quoted_spread_bps"], 20)
        self.assertLess(spread["final_equity"], baseline["final_equity"])

    def test_rejects_invalid_spread_assumption(self):
        with self.assertRaises(ValueError):
            run_sma_backtest(make_candles([100.0] * 80), spread_bps=-1)
        with self.assertRaises(ValueError):
            run_sma_backtest(make_candles([100.0] * 80), spread_bps=1001)

    def test_rejects_inconsistent_ohlc_and_invalid_volume(self):
        candles = make_candles([100.0] * 80)
        candles[20][2] = 99.0
        with self.assertRaises(ValueError):
            run_sma_backtest(candles)
        candles = make_candles([100.0] * 80)
        candles[20][5] = -1.0
        with self.assertRaises(ValueError):
            run_sma_backtest(candles)

    def test_rejects_unsorted_candles(self):
        candles = make_candles([100.0] * 80)
        candles[20], candles[21] = candles[21], candles[20]
        with self.assertRaises(ValueError):
            run_sma_backtest(candles)


if __name__ == "__main__":
    unittest.main()
