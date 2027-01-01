import base64
import tempfile
import unittest
from unittest.mock import patch

from central.analysis_export import append_analysis_to_github, render_analysis_entry
from central.server import CentralStore


def forecast_record():
    return {
        "id": "forecast-test-001",
        "kind": "market_forecast",
        "symbol": "BTCUSDT",
        "interval": "1h",
        "source": "CoinBoss",
        "market_data_source": "CoinBoss public futures fallback",
        "observed_at": "2027-01-01T12:00:00+00:00",
        "last_candle_close_time": "2027-01-01T11:59:59+00:00",
        "created_at": "2027-01-01T12:00:01+00:00",
        "reference_price": 95000,
        "decision_status": "sem_entrada",
        "market_context": {
            "indicators": {"sma20": 94900, "sma50": 94800, "rsi14": 54.2, "atr14": 420, "volume_vs_avg20": 1.2},
            "levels": {"support": 93000, "resistance": 97000},
            "liquidity": {"status": "unavailable"},
        },
        "decision": {"direction": None, "reason": "Confirmação insuficiente."},
        "roles": [{"agent": "Analista Técnico", "finding": "SMA20 acima da SMA50."}],
        "evaluation_status": "pending",
        "evaluation": {},
    }


class AnalysisExportTests(unittest.TestCase):
    def test_render_includes_date_asset_timeframe_source_and_indicators(self):
        rendered = render_analysis_entry(forecast_record())
        self.assertIn("BTCUSDT / 1h", rendered)
        self.assertIn("2027-01-01", rendered)
        self.assertIn("CoinBoss public futures fallback", rendered)
        self.assertIn("SMA20: 94900", rendered)
        self.assertIn("RSI14: 54.2", rendered)
        self.assertIn("Confirmação insuficiente.", rendered)
        self.assertIn("central-forecast:forecast-test-001", rendered)

    def test_missing_token_keeps_export_blocked_without_network(self):
        with patch.dict("os.environ", {}, clear=True):
            result = append_analysis_to_github(forecast_record())
        self.assertEqual(result["status"], "blocked_missing_token")

    @patch("central.analysis_export.requests.put")
    @patch("central.analysis_export.requests.get")
    def test_append_writes_markdown_and_is_idempotent(self, get, put):
        existing = "# Registro\n"
        get.return_value.status_code = 200
        get.return_value.json.return_value = {
            "content": base64.b64encode(existing.encode()).decode(),
            "sha": "blob-sha",
        }
        put.return_value.status_code = 201
        put.return_value.json.return_value = {"commit": {"sha": "commit-sha"}}
        result = append_analysis_to_github(forecast_record(), token="test-token")
        self.assertEqual(result["status"], "exported")
        self.assertEqual(result["commit_sha"], "commit-sha")
        payload = put.call_args.kwargs["json"]
        decoded = base64.b64decode(payload["content"]).decode()
        self.assertIn("central-forecast:forecast-test-001", decoded)
        self.assertIn("## 2027-01-01", decoded)
        self.assertEqual(payload["sha"], "blob-sha")

        get.return_value.json.return_value = {
            "content": base64.b64encode(decoded.encode()).decode(),
            "sha": "new-blob-sha",
        }
        put.reset_mock()
        duplicate = append_analysis_to_github(forecast_record(), token="test-token")
        self.assertTrue(duplicate["already_present"])
        put.assert_not_called()

    def test_database_outbox_persists_pending_record_and_marks_exported(self):
        with tempfile.TemporaryDirectory() as directory:
            store = CentralStore(f"{directory}/central.sqlite3")
            record = forecast_record()
            record.pop("id")
            created = store.create_market_forecast(record)
            forecast_id = created["id"]
            pending = store.list_market_forecast_exports(pending_only=True)
            self.assertEqual(len(pending), 1)
            self.assertEqual(pending[0]["payload"]["id"], forecast_id)
            updated = store.update_market_forecast_export(
                pending[0]["event_id"], {"status": "exported", "commit_sha": "commit-sha"}
            )
            self.assertEqual(updated["status"], "exported")
            self.assertEqual(updated["github_commit"], "commit-sha")
            self.assertEqual(store.list_market_forecast_exports(pending_only=True), [])
            evaluated = {**record, "evaluation_status": "completed",
                         "evaluation": {"1h": {"status": "evaluated", "observed_price": 96000,
                                               "return_pct": 1.05, "evaluated_at": "2027-01-01T13:00:00+00:00"}}}
            store.update_market_forecast(forecast_id, evaluated)
            events = store.list_market_forecast_exports(pending_only=True)
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0]["event_type"], "evaluation_update")
            self.assertEqual(events[0]["payload"]["forecast"]["evaluation_status"], "completed")


if __name__ == "__main__":
    unittest.main()
