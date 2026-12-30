import unittest

from central.backtesting import run_sma_backtest, run_walk_forward_backtest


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


    def test_walk_forward_accepts_999_candles_and_rejects_1000(self):
        candles = make_candles([100.0 + index * 0.01 for index in range(999)])
        result = run_walk_forward_backtest(candles, train_window=200, test_window=100)
        self.assertGreater(result["folds_count"], 0)
        with self.assertRaises(ValueError):
            run_walk_forward_backtest(
                make_candles([100.0 + index * 0.01 for index in range(1000)]),
                train_window=200, test_window=100,
            )

    def test_accepts_999_candles_and_rejects_1000(self):
        result = run_sma_backtest(make_candles([100.0 + index * 0.01 for index in range(999)]))
        self.assertEqual(result["candles"], 999)
        with self.assertRaises(ValueError):
            run_sma_backtest(make_candles([100.0 + index * 0.01 for index in range(1000)]))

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

    def test_walk_forward_uses_expanding_train_and_later_test_windows(self):
        closes = [100 + i for i in range(500)]
        result = run_walk_forward_backtest(
            make_candles(closes), fee_bps=0, slippage_bps=0, spread_bps=0
        )
        self.assertEqual(result["folds_count"], 3)
        self.assertEqual(result["folds"][0]["training_candles"], 200)
        self.assertEqual(result["folds"][0]["test_candles"], 100)
        self.assertEqual(result["folds"][0]["test_start_time_ms"], 200 * 60000)
        self.assertEqual(result["folds"][1]["training_candles"], 300)
        self.assertEqual(result["folds"][1]["test_start_time_ms"], 300 * 60000)
        for fold in result["folds"]:
            self.assertLess(fold["selected_fast_period"], fold["selected_slow_period"])
            self.assertGreater(fold["test_start_time_ms"], fold["training_end_time_ms"])
        self.assertGreater(result["out_of_sample_compounded_return_pct"], 0)

    def test_walk_forward_reports_training_candidate_return_dispersion(self):
        closes = [100 + i for i in range(500)]
        result = run_walk_forward_backtest(
            make_candles(closes), fee_bps=0, slippage_bps=0, spread_bps=0
        )
        fold = result["folds"][0]
        self.assertEqual(fold["training_candidate_count"], 9)
        self.assertLessEqual(
            fold["training_candidate_return_min_pct"],
            fold["training_candidate_return_median_pct"],
        )
        self.assertLessEqual(
            fold["training_candidate_return_median_pct"],
            fold["training_candidate_return_max_pct"],
        )
        self.assertAlmostEqual(
            fold["training_candidate_return_range_pct"],
            fold["training_candidate_return_max_pct"]
            - fold["training_candidate_return_min_pct"],
            places=5,
        )
        self.assertAlmostEqual(
            fold["selected_training_return_premium_vs_median_pct"],
            fold["training_net_return_pct"]
            - fold["training_candidate_return_median_pct"],
            places=5,
        )
        self.assertGreaterEqual(
            fold["selected_training_return_premium_vs_median_pct"], 0
        )

    def test_walk_forward_parameter_selection_does_not_see_future_test_data(self):
        training = [100 + i for i in range(200)]
        first = run_walk_forward_backtest(
            make_candles(training + [300 + i for i in range(300)]),
            fee_bps=0, slippage_bps=0, spread_bps=0,
        )
        second = run_walk_forward_backtest(
            make_candles(training + [500 - i for i in range(300)]),
            fee_bps=0, slippage_bps=0, spread_bps=0,
        )
        self.assertEqual(
            (first["folds"][0]["selected_fast_period"], first["folds"][0]["selected_slow_period"]),
            (second["folds"][0]["selected_fast_period"], second["folds"][0]["selected_slow_period"]),
        )

    def test_walk_forward_requires_full_train_and_test_window(self):
        with self.assertRaises(ValueError):
            run_walk_forward_backtest(make_candles([100.0] * 250), spread_bps=0)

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
