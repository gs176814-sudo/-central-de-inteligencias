import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from central.forecast_evaluation import (
    apply_forecast_evaluation, evaluate_market_forecast, matured_pending_horizons,
    summarize_forecast_performance,
)


def forecast(direction="long", reference=100.0):
    observed = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)
    return {
        "kind": "market_forecast", "symbol": "BTCUSDT", "interval": "1h",
        "source": "Binance Spot public candles", "market_data_source": "Binance Spot",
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


    def test_unsupported_source_stays_pending_until_each_horizon_matures(self):
        record = forecast()
        record["market_data_source"] = "Manual CSV: Quotex"
        record["source"] = "Binance Spot public candles"
        now = datetime.fromisoformat(record["observed_at"]) + timedelta(minutes=30)
        with patch("central.forecast_evaluation.fetch_evaluation_candles") as fetch:
            result = evaluate_market_forecast(record, now)
        fetch.assert_not_called()
        self.assertEqual(result, record)

        now = datetime.fromisoformat(record["observed_at"]) + timedelta(hours=1, minutes=6, seconds=30)
        with patch("central.forecast_evaluation.fetch_evaluation_candles") as fetch:
            result = evaluate_market_forecast(record, now)
        fetch.assert_not_called()
        self.assertEqual(result["evaluation"]["1h"]["status"], "unavailable")
        self.assertEqual(result["evaluation"]["4h"]["status"], "pending")
        self.assertEqual(result["evaluation_status"], "pending")
        self.assertEqual(result["evaluation"]["1h"]["market_data_source"], "Manual CSV: Quotex")

    def test_unknown_source_is_not_assumed_to_be_binance(self):
        record = forecast()
        record["source"] = "unknown"
        record["market_data_source"] = "unknown"
        now = datetime.fromisoformat(record["observed_at"]) + timedelta(hours=1, minutes=6, seconds=30)
        with patch("central.forecast_evaluation.fetch_evaluation_candles") as fetch:
            result = evaluate_market_forecast(record, now)
        fetch.assert_not_called()
        self.assertEqual(result["evaluation"]["1h"]["status"], "unavailable")
        self.assertEqual(result["evaluation"]["4h"]["status"], "pending")

    def test_legacy_binance_source_fallback_remains_supported(self):
        record = forecast()
        record.pop("market_data_source")
        record["source"] = "Binance Spot public candles"
        now = datetime.fromisoformat(record["observed_at"]) + timedelta(hours=1, minutes=6, seconds=30)
        with patch("central.forecast_evaluation.fetch_evaluation_candles", return_value=[]) as fetch:
            result = evaluate_market_forecast(record, now)
        fetch.assert_called_once()
        self.assertEqual(result["evaluation"]["1h"]["status"], "unavailable")

    def test_performance_summary_hides_accuracy_below_minimum_sample(self):
        records = []
        for index in range(29):
            record = forecast("long")
            record["source"] = "Binance Spot public OHLCV"
            record["market_context"] = {"bias": "bullish"}
            record["evaluation"]["1h"] = {
                "status": "evaluated",
                "direction_correct": index < 20,
                "directional_return_pct": 1.0 if index < 20 else -1.0,
            }
            records.append(record)
        summary = summarize_forecast_performance(records)
        self.assertEqual(summary["groups_count"], 1)
        group = summary["groups"][0]
        self.assertEqual(group["n"], 29)
        self.assertEqual(group["sample_status"], "insufficient_sample")
        self.assertIsNone(group["accuracy_pct"])
        self.assertIsNone(group["wilson_95_pct"])

    def test_performance_summary_groups_by_asset_timeframe_source_provider_regime_direction_and_horizon(self):
        records = []
        for index in range(30):
            record = forecast("long")
            record["source"] = "Binance Spot public OHLCV"
            record["market_context"] = {"bias": "bullish"}
            record["evaluation"]["1h"] = {
                "status": "evaluated",
                "direction_correct": index < 20,
                "directional_return_pct": 1.5 if index < 20 else -0.5,
            }
            records.append(record)
        for index in range(30):
            record = forecast("short")
            record.update({"symbol": "ETHUSDT", "interval": "4h", "source": "Manual CSV: Quotex"})
            record["market_context"] = {"bias": "bearish"}
            record["evaluation"]["4h"] = {
                "status": "evaluated",
                "direction_correct": index < 18,
                "directional_return_pct": 2.0 if index < 18 else -1.0,
            }
            records.append(record)
        summary = summarize_forecast_performance(records)
        self.assertEqual(summary["groups_count"], 2)
        self.assertEqual(summary["directional_outcomes"], 60)
        first = next(x for x in summary["groups"] if x["symbol"] == "BTCUSDT")
        second = next(x for x in summary["groups"] if x["symbol"] == "ETHUSDT")
        self.assertEqual(first["accuracy_pct"], 66.6667)
        self.assertEqual(first["sample_status"], "provisional_sample")
        self.assertIsNotNone(first["wilson_95_pct"])
        self.assertEqual(second["source"], "Manual CSV: Quotex")
        self.assertEqual(second["regime"], "bearish")
        self.assertEqual(second["direction"], "short")
        self.assertEqual(second["horizon"], "4h")
        self.assertEqual(second["sample_status"], "provisional_sample")

    def test_performance_summary_does_not_count_unavailable_or_no_entry_as_directional(self):
        record = forecast(None)
        record["evaluation"]["1h"] = {
            "status": "evaluated", "direction_correct": None,
            "directional_return_pct": None,
        }
        record["evaluation"]["4h"] = {"status": "unavailable"}
        invalid = forecast("long")
        invalid["evaluation"]["1h"] = {
            "status": "evaluated", "direction_correct": "true",
            "directional_return_pct": 1.0,
        }
        summary = summarize_forecast_performance([record, invalid])
        self.assertEqual(summary["evaluated_horizons"], 2)
        self.assertEqual(summary["non_directional_outcomes"], 1)
        self.assertEqual(summary["invalid_outcomes"], 1)
        self.assertEqual(summary["unavailable_horizons"], 1)
        self.assertEqual(summary["groups_count"], 0)

    def test_performance_summary_keeps_ai_providers_separate_for_same_market_group(self):
        records = []
        for provider in ("openai", "google"):
            for index in range(30):
                record = forecast("long")
                record["source"] = "Binance Spot public OHLCV"
                record["provider"] = provider
                record["market_context"] = {"bias": "bullish"}
                record["evaluation"]["1h"] = {
                    "status": "evaluated",
                    "direction_correct": index < 20,
                    "directional_return_pct": 1.0 if index < 20 else -1.0,
                }
                records.append(record)
        summary = summarize_forecast_performance(records)
        self.assertEqual(summary["groups_count"], 2)
        self.assertEqual({group["provider"] for group in summary["groups"]}, {"openai", "google"})
        self.assertEqual({group["source"] for group in summary["groups"]}, {"Binance Spot public OHLCV"})
        self.assertEqual({group["n"] for group in summary["groups"]}, {30})

    def test_performance_summary_keeps_sources_separate_for_same_market_group(self):
        records = []
        for source in ("Binance Spot public OHLCV", "Manual CSV: Quotex"):
            for index in range(30):
                record = forecast("long")
                record["source"] = source
                record["evaluation"]["1h"] = {
                    "status": "evaluated",
                    "direction_correct": index < 20,
                    "directional_return_pct": 1.0 if index < 20 else -1.0,
                }
                records.append(record)
        summary = summarize_forecast_performance(records)
        self.assertEqual(summary["groups_count"], 2)
        self.assertEqual({group["source"] for group in summary["groups"]}, {
            "Binance Spot public OHLCV", "Manual CSV: Quotex",
        })
        self.assertEqual({group["n"] for group in summary["groups"]}, {30})

    def test_kraken_and_okx_forecasts_use_their_own_evaluation_source(self):
        now = datetime.fromisoformat(forecast()["observed_at"]) + timedelta(hours=25)
        for source, symbol in (("Kraken Spot", "XBTUSD"), ("OKX Spot", "BTC-USDT")):
            with self.subTest(source=source):
                record = forecast("long")
                record["symbol"] = symbol
                record["market_data_source"] = source
                with (
                    patch("central.forecast_evaluation.fetch_evaluation_candles", return_value=[]) as fetch,
                    patch("central.forecast_evaluation.apply_forecast_evaluation", return_value=record) as apply,
                ):
                    result = evaluate_market_forecast(record, now)
                self.assertIs(result, record)
                fetch.assert_called_once_with(
                    symbol, record["last_candle_close_time"], now,
                    market_data_source=source,
                )
                self.assertEqual(apply.call_args.kwargs["source_label"], source + " public 5m candle close")

    def test_source_specific_evaluation_fetch_uses_kraken_and_okx_adapters(self):
        observed = forecast()["last_candle_close_time"]
        candles = [[index, "100", "101", "99", "100", "1", index + 299999] for index in range(60)]
        with patch("central.kraken_spot.fetch_spot_ohlc", return_value=(candles, {})) as kraken:
            from central.forecast_evaluation import fetch_evaluation_candles
            result = fetch_evaluation_candles("XBTUSD", observed, market_data_source="Kraken Spot")
        self.assertEqual(result, candles)
        kraken.assert_called_once_with("XBTUSD", "5m", 500)

        with patch("central.okx_spot.fetch_spot_ohlc", return_value=(candles, {})) as okx:
            result = fetch_evaluation_candles("BTC-USDT", observed, market_data_source="OKX Spot")
        self.assertEqual(result, candles)
        okx.assert_called_once_with("BTC-USDT", "5m", 500)

    def test_non_binance_forecasts_are_not_evaluated_using_binance_proxy(self):
        for source in ("MetaTrader5 local bridge", "Manual CSV: Quotex"):
            with self.subTest(source=source):
                record = forecast()
                record["source"] = source
                record["market_data_source"] = (
                    "MetaTrader5" if source.startswith("MetaTrader5") else source
                )
                now = datetime.fromisoformat(record["observed_at"]) + timedelta(hours=25)
                with patch("central.forecast_evaluation.fetch_evaluation_candles") as fetch:
                    result = evaluate_market_forecast(record, now)
                fetch.assert_not_called()
                self.assertEqual(result["evaluation_status"], "unavailable")
                self.assertEqual(result["evaluation"]["1h"]["status"], "unavailable")
                self.assertIn("não usa candles de outra corretora como proxy", result["evaluation"]["1h"]["reason"])


if __name__ == "__main__":
    unittest.main()
