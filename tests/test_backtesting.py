import unittest
from unittest.mock import patch

from central.backtesting import (
    _newey_west_oos_diagnostics, run_sma_backtest, run_walk_forward_backtest,
)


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


    def test_walk_forward_accepts_999_candles_and_rejects_above_3000(self):
        candles = make_candles([100.0 + index * 0.01 for index in range(999)])
        result = run_walk_forward_backtest(candles, train_window=200, test_window=100)
        self.assertGreater(result["folds_count"], 0)
        with self.assertRaises(ValueError):
            run_walk_forward_backtest(
                make_candles([100.0 + index * 0.01 for index in range(3001)]),
                train_window=200, test_window=100,
            )

    def test_accepts_999_candles_and_rejects_above_3000(self):
        result = run_sma_backtest(make_candles([100.0 + index * 0.01 for index in range(999)]))
        self.assertEqual(result["candles"], 999)
        with self.assertRaises(ValueError):
            run_sma_backtest(make_candles([100.0 + index * 0.01 for index in range(3001)]))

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

    def test_sma_backtest_accepts_3000_closed_candles(self):
        result = run_sma_backtest(make_candles([100.0] * 3000))
        self.assertEqual(result["candles"], 3000)

    def test_walk_forward_runs_full_3000_candle_history_and_keeps_evidence_gate(self):
        result = run_walk_forward_backtest(
            make_candles([100.0 + index * 0.01 for index in range(3000)]),
            train_window=200, test_window=100,
        )
        self.assertEqual(result["folds_count"], 28)
        self.assertEqual(result["evidence_status"], "insufficient_oos_evidence")
        self.assertEqual(result["statistical_validation"], "not_established")
        self.assertEqual(result["statistical_diagnostics"]["status"], "insufficient_sample")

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

    @patch("central.backtesting.run_sma_backtest")
    def test_walk_forward_selects_by_inner_validation_stability_not_full_train_return(self, run):
        def fake_backtest(
            candles, initial_capital=1000.0, fee_bps=10.0, slippage_bps=5.0,
            spread_bps=0.0, fast_period=20, slow_period=50,
            evaluation_start_index=50,
        ):
            params = (fast_period, slow_period)
            if evaluation_start_index == 50:
                # Deliberately make a single full-training winner different from
                # the candidate with the stronger inner-validation stability.
                training_return = 80.0 if params == (10, 40) else 0.5
                return {
                    "fast_period": fast_period, "slow_period": slow_period,
                    "net_return_pct": training_return, "max_drawdown_pct": 30.0,
                    "trades": 1, "final_equity": initial_capital * (1 + training_return / 100),
                    "buy_hold_return_pct": 0.0,
                }
            if evaluation_start_index in (99, 149):
                validation_returns = {
                    (10, 40): (10.0, 0.0),
                    (20, 50): (4.0, 4.0),
                    (30, 60): (7.0, -1.0),
                }
                sequence = validation_returns.get(params, (-5.0, -5.0))
                value = sequence[0] if evaluation_start_index == 99 else sequence[1]
                return {
                    "fast_period": fast_period, "slow_period": slow_period,
                    "net_return_pct": value, "max_drawdown_pct": 4.0,
                    "trades": 2, "final_equity": initial_capital * (1 + value / 100),
                    "buy_hold_return_pct": 0.0,
                }
            # The outer OOS test is scored only after selection is complete.
            return {
                "fast_period": fast_period, "slow_period": slow_period,
                "net_return_pct": 1.0, "max_drawdown_pct": 3.0,
                "trades": 1, "final_equity": initial_capital * 1.01,
                "buy_hold_return_pct": 0.5,
            }

        run.side_effect = fake_backtest
        result = run_walk_forward_backtest(
            make_candles([100 + i for i in range(250)]),
            fee_bps=0, slippage_bps=0, spread_bps=0,
            train_window=200, test_window=50,
        )
        fold = result["folds"][0]
        self.assertEqual((fold["selected_fast_period"], fold["selected_slow_period"]), (20, 50))
        self.assertEqual(fold["training_validation_folds_count"], 2)
        self.assertEqual(fold["training_validation_median_net_return_pct"], 4.0)
        self.assertEqual(fold["training_validation_mad_net_return_pct"], 0.0)
        self.assertEqual(fold["training_validation_robust_score_pct"], 4.0)
        self.assertEqual(fold["training_validation_positive_fold_ratio_pct"], 100.0)
        self.assertEqual(fold["training_net_return_pct"], 0.5)
        self.assertIn("blocos internos sequenciais", result["parameter_selection"])
        self.assertEqual(result["parameter_selection_method"], "inner_expanding_validation_median_return")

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

    def test_walk_forward_labels_small_oos_samples_as_insufficient(self):
        result = run_walk_forward_backtest(
            make_candles([100.0 + index * 0.01 for index in range(999)]),
            train_window=200, test_window=100,
        )
        self.assertEqual(result["evidence_status"], "insufficient_oos_evidence")
        self.assertEqual(result["conclusion_status"], "descriptive_only")
        self.assertEqual(result["statistical_validation"], "not_established")
        self.assertTrue(result["evidence_reasons"])
        self.assertEqual(result["spread_evidence"]["status"], "assumption_only")
        self.assertFalse(result["spread_evidence"]["observed"])
        self.assertEqual(result["spread_evidence"]["entry_spread_bps"], result["spread_evidence"]["exit_spread_bps"])

    def test_sma_backtest_marks_spread_as_assumption_not_observation(self):
        result = run_sma_backtest(make_candles([100.0 + index for index in range(100)]), spread_bps=12)
        self.assertEqual(result["spread_evidence"]["source"], "user_supplied_parameter")
        self.assertFalse(result["spread_evidence"]["observed"])
        self.assertEqual(result["spread_evidence"]["exit_spread_bps"], 12)

    def test_hac_diagnostic_requires_twenty_folds_and_thirty_trades(self):
        folds = [{"out_of_sample_net_return_pct": float(index % 5 - 1)} for index in range(19)]
        result = _newey_west_oos_diagnostics(folds, 30)
        self.assertEqual(result["status"], "insufficient_sample")
        self.assertIsNone(result["hac_ci95_pct"])
        enough_trades = _newey_west_oos_diagnostics(folds + [
            {"out_of_sample_net_return_pct": 1.0}
        ], 30)
        self.assertEqual(enough_trades["status"], "provisional_hac_diagnostic")
        self.assertEqual(enough_trades["n_folds"], 20)
        self.assertEqual(enough_trades["hac_lags"], 2)
        self.assertLess(enough_trades["hac_ci95_pct"]["lower"], enough_trades["mean_fold_return_pct"])
        self.assertGreater(enough_trades["hac_ci95_pct"]["upper"], enough_trades["mean_fold_return_pct"])
        self.assertIn("não estabelece significância", enough_trades["interpretation"])

    def test_hac_diagnostic_remains_insufficient_below_trade_minimum(self):
        folds = [{"out_of_sample_net_return_pct": float(index % 4 - 1)} for index in range(25)]
        result = _newey_west_oos_diagnostics(folds, 29)
        self.assertEqual(result["status"], "insufficient_sample")
        self.assertIsNone(result["hac_ci95_pct"])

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
