import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from central.forecast_evaluation import (
    apply_forecast_evaluation, evaluate_market_forecast, matured_pending_horizons,
)


def forecast(direction="long", reference=100.0):
    observed = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)
    return {
        "kind": "market_forecast", "symbol": "BTCUSDT", "interval": "1h",
        "observed_at": observed.isoformat(), "last_candle_close_time": observed.isoformat(), "reference_price": reference,
        "decision": {"direction": direction},
        "evaluation_status": "pending",
        "evaluation": {
            horizon: {"status": "pending"}
            for horizon in ("1h", "4h", "12h", "24h")
        },
    }


def candle(close_time, close_price):
    open_time = close_time - 5 * 60 * 1000 + 1
    return [open_time, "100", "102", "99", str(close_price), "1",
            close_time, "0", 1, "0", "0", "0"]


class ForecastEvaluationTests(unittest.TestCase):
    def test_only_matured_horizons_are_selected(self):
        now = datetime(2026, 12, 27, 13, 6, 30, tzinfo=timezone.utc)
        self.assertEqual(matured_pending_horizons(forecast(), now), ["1h"])

    def test_long_forecast_records_raw_and_directional_return(self):
        record = forecast("long")
        observed = datetime.fromisoformat(record["observed_at"])
        target = observed + timedelta(hours=1)
        close_ms = int((target + timedelta(minutes=5)).timestamp() * 1000)
        now = target + timedelta(minutes=6, seconds=30)
        result = apply_forecast_evaluation(record, [candle(close_ms, 103.0)], now)
        self.assertEqual(result["evaluation"]["1h"]["status"], "evaluated")
        self.assertAlmostEqual(result["evaluation"]["1h"]["return_pct"], 3.0)
        self.assertAlmostEqual(result["evaluation"]["1h"]["directional_return_pct"], 3.0)
        self.assertTrue(result["evaluation"]["1h"]["direction_correct"])
        self.assertIn("excludes fees", result["evaluation"]["1h"]["return_basis"])
        self.assertEqual(result["evaluation_status"], "pending")
        self.assertEqual(record["evaluation"]["1h"]["status"], "pending")

    def test_short_forecast_uses_inverse_directional_return(self):
        record = forecast("short")
        observed = datetime.fromisoformat(record["observed_at"])
        target = observed + timedelta(hours=1)
        close_ms = int((target + timedelta(minutes=5)).timestamp() * 1000)
        now = target + timedelta(minutes=6, seconds=30)
        result = apply_forecast_evaluation(record, [candle(close_ms, 97.0)], now)
        self.assertAlmostEqual(result["evaluation"]["1h"]["directional_return_pct"], 3.0)
        self.assertTrue(result["evaluation"]["1h"]["direction_correct"])

    def test_flat_price_is_neutral_not_a_directional_miss(self):
        record = forecast("long")
        observed = datetime.fromisoformat(record["observed_at"])
        target = observed + timedelta(hours=1)
        close_ms = int((target + timedelta(minutes=5)).timestamp() * 1000)
        now = target + timedelta(minutes=6, seconds=30)
        result = apply_forecast_evaluation(record, [candle(close_ms, 100.0)], now)
        self.assertAlmostEqual(result["evaluation"]["1h"]["return_pct"], 0.0)
        self.assertIsNone(result["evaluation"]["1h"]["direction_correct"])

    def test_no_entry_records_market_return_without_directional_hit(self):
        record = forecast(None)
        observed = datetime.fromisoformat(record["observed_at"])
        target = observed + timedelta(hours=1)
        close_ms = int((target + timedelta(minutes=5)).timestamp() * 1000)
        now = target + timedelta(minutes=6, seconds=30)
        result = apply_forecast_evaluation(record, [candle(close_ms, 103.0)], now)
        self.assertAlmostEqual(result["evaluation"]["1h"]["return_pct"], 3.0)
        self.assertIsNone(result["evaluation"]["1h"]["directional_return_pct"])
        self.assertIsNone(result["evaluation"]["1h"]["direction_correct"])

    def test_missing_candle_is_marked_unavailable_not_guessed(self):
        record = forecast()
        observed = datetime.fromisoformat(record["observed_at"])
        now = observed + timedelta(hours=1, minutes=7)
        result = apply_forecast_evaluation(record, [], now)
        self.assertEqual(result["evaluation"]["1h"]["status"], "unavailable")
        self.assertEqual(result["evaluation_status"], "pending")

    def test_mixed_evaluated_and_unavailable_horizons_are_partial(self):
        record = forecast()
        observed = datetime.fromisoformat(record["observed_at"])
        target = observed + timedelta(hours=1)
        close_ms = int((target + timedelta(minutes=5)).timestamp() * 1000)
        now = observed + timedelta(hours=25)
        result = apply_forecast_evaluation(record, [candle(close_ms, 103.0)], now)
        self.assertEqual(result["evaluation"]["1h"]["status"], "evaluated")
        self.assertEqual(result["evaluation"]["4h"]["status"], "unavailable")
        self.assertEqual(result["evaluation_status"], "partial")

    def test_missing_horizon_state_is_treated_as_pending(self):
        record = forecast()
        record["evaluation"].pop("1h")
        now = datetime(2026, 12, 27, 13, 6, 30, tzinfo=timezone.utc)
        self.assertEqual(matured_pending_horizons(record, now), ["1h"])

    def test_evaluator_does_not_fetch_before_any_horizon_matures(self):
        record = forecast()
        now = datetime.fromisoformat(record["observed_at"]) + timedelta(minutes=30)
        with patch("central.forecast_evaluation.fetch_evaluation_candles") as fetch:
            result = evaluate_market_forecast(record, now)
        fetch.assert_not_called()
        self.assertEqual(result, record)


    def test_non_binance_forecasts_are_not_evaluated_using_binance_proxy(self):
        for source in ("MetaTrader5 local bridge", "Manual CSV: Quotex"):
            with self.subTest(source=source):
                record = forecast()
                record["source"] = source
                now = datetime.fromisoformat(record["observed_at"]) + timedelta(hours=25)
                with patch("central.forecast_evaluation.fetch_evaluation_candles") as fetch:
                    result = evaluate_market_forecast(record, now)
                fetch.assert_not_called()
                self.assertEqual(result["evaluation_status"], "unavailable")
                self.assertEqual(result["evaluation"]["1h"]["status"], "unavailable")
                self.assertIn("somente Binance Spot", result["evaluation"]["1h"]["reason"])


if __name__ == "__main__":
    unittest.main()
