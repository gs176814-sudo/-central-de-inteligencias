import os
import hashlib
import hmac
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from central.market_intelligence import MarketDataError
from central.server import app, configured_store, validate_mt5_snapshot, _build_market_agent_review
from central.paper_trading import open_paper_trade


TOKEN = "test-token-that-is-long-enough-123456"


def market_snapshot():
    return {
        "symbol": "BTCUSDT",
        "market": "Binance Spot",
        "interval": "1h",
        "source": "Binance public market-data API",
        "observed_at": "2026-12-27T12:00:00+00:00",
        "last_candle_close_time": "2026-12-27T11:59:59+00:00",
        "price": 100.0,
        "volume": 120.0,
        "volume_evidence": {"status": "available", "volume_type": "exchange_reported", "latest_closed_candle_volume": 120.0},
        "technical_evidence": {
            "status": "validated", "sample_size": 100,
            "ohlc_validation": "passed", "chronological_order": "strictly_increasing",
            "timestamp_validation": "passed",
        },
        "indicators": {
            "sma20": 98.0,
            "sma50": 95.0,
            "rsi14": 62.0,
            "volume_vs_avg20": 1.2,
            "average_volume20": 100.0,
            "volume_sma5_vs_avg20": 1.1,
            "taker_buy_ratio_20": 0.54,
        },
        "levels": {"support_20": 90.0, "resistance_20": 105.0},
        "bias": "altista",
        "rationale": "Snapshot sintético de teste.",
        "limitations": ["Dados simulados no teste."],
    }





def mt5_payload(symbol="EURUSD", timeframe="1h", now=None, rates=None):
    now = now or datetime.now(timezone.utc)
    now_seconds = int(now.timestamp())
    base = (now_seconds // 3600) * 3600 - 60 * 3600
    if rates is None:
        rates = [{
            "time": base + i * 3600,
            "open": 100.0, "high": 100.2, "low": 99.8, "close": 100.1,
            "tick_volume": 120.0 + i, "spread": 2, "real_volume": 0.0,
        } for i in range(60)]
    return {
        "schema_version": 1, "source": "MetaTrader5", "symbol": symbol,
        "timeframe": timeframe, "collected_at": now.isoformat(),
        "tick": {
            "time_msc": now_seconds * 1000, "bid": 100.0, "ask": 100.1,
            "last": 100.05, "volume": 0, "volume_real": 0.0, "flags": 2,
        },
        "rates": rates,
    }


def manual_csv_payload(venue="Quotex", symbol="EURUSD_otc", timeframe="1h", now=None, close_override=None):
    now = now or datetime.now(timezone.utc)
    floor = int(now.timestamp()) // 3600 * 3600
    start = floor - 60 * 3600
    lines = ["time,open,high,low,close,volume"]
    for index in range(60):
        candle_time = start + index * 3600
        close = close_override if index == 58 and close_override is not None else 1.1005
        high = max(1.1010, close + 0.001)
        lines.append(
            f"{candle_time},1.1000,{high:.6f},1.0990,{close:.6f},{120 + index}"
        )
    return {
        "venue": venue, "symbol": symbol, "timeframe": timeframe,
        "csv_text": "\n".join(lines),
    }


class MarketApiRouteTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "CENTRAL_API_TOKEN": TOKEN,
            "CENTRAL_DATABASE_PATH": str(Path(self.temp.name) / "market-api.sqlite3"),
        }, clear=True)
        self.env.start()
        self.client = TestClient(app, base_url="https://example.test")
        self.headers = {"Authorization": "Bearer " + TOKEN}

    def tearDown(self):
        self.client.close()
        self.env.stop()
        self.temp.cleanup()

    def test_session_cookie_slides_forward_on_authenticated_activity(self):
        expires = int(datetime.now(timezone.utc).timestamp()) + 60
        message = f"central-session:{expires}".encode("utf-8")
        signature = hmac.new(TOKEN.encode("utf-8"), message, hashlib.sha256).hexdigest()
        self.client.cookies.set("central_session", f"{expires}.{signature}")

        response = self.client.get("/api/session/status")
        self.assertEqual(response.status_code, 200)
        set_cookie = response.headers.get("set-cookie", "")
        self.assertIn("central_session=", set_cookie)
        refreshed = set_cookie.split("central_session=", 1)[1].split(";", 1)[0]
        self.assertGreater(int(refreshed.split(".", 1)[0]), expires)
        self.assertIn("httponly", set_cookie.lower())

    def test_expired_session_cookie_is_rejected(self):
        self.client.cookies.set("central_session", "1.invalid")
        response = self.client.get("/api/session/status")
        self.assertEqual(response.status_code, 401)

    def test_automatic_monitor_uses_near_trigger_order_book_spread(self):
        from datetime import timedelta

        store = configured_store()
        entry_observed_at = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
        trade = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 0, "slippage_bps": 0, "spread_bps": 20,
            "observed_at": entry_observed_at, "interval": "1h",
            "stop_price": 95, "target_price": 110,
        })
        saved = store.create_paper_trade(trade)
        created_at = datetime.fromisoformat(saved["created_at"])
        prior_start = int((created_at - timedelta(hours=1)).timestamp() * 1000)
        trigger_start = int((created_at + timedelta(hours=1)).timestamp() * 1000)
        prior = [prior_start, "100", "104", "99", "101", "10", prior_start + 3_599_999]
        trigger = [trigger_start, "100", "104", "94", "98", "10", trigger_start + 3_599_999]
        trigger_close = datetime.fromtimestamp(trigger[6] / 1000, timezone.utc)
        snapshot_at = (trigger_close + timedelta(seconds=10)).isoformat()
        with (
            patch("central.server.fetch_klines", return_value=[prior, trigger]) as fetch_candles,
            patch("central.server.fetch_order_book", return_value={"snapshot_id": 123}) as fetch_book,
            patch("central.server.analyze_order_book", return_value={
                "spread_bps": 40.0,
                "observed_at": snapshot_at,
                "observed_at_source": "local_receipt_time",
            }) as analyze,
        ):
            response = self.client.post("/api/paper/trades/monitor", headers=self.headers)

        self.assertEqual(response.status_code, 200, response.text)
        result = response.json()["results"][0]
        self.assertEqual(result["status"], "closed")
        self.assertEqual(result["exit_spread_bps"], 40)
        self.assertIn("automatic monitor", result["exit_spread_source"])
        self.assertEqual(result["exit_spread_observed_at_source"], "local_receipt_time")
        self.assertAlmostEqual(result["exit_spread_lag_seconds"], 10, places=2)
        fetch_candles.assert_called_once_with("BTCUSDT", "1h", 60)
        fetch_book.assert_called_once_with("BTCUSDT", limit=5)
        analyze.assert_called_once_with({"snapshot_id": 123})

    @patch("central.server.fetch_order_book", return_value={"snapshot_id": 123})
    @patch("central.server.analyze_order_book", return_value={
        "spread_bps": 40.0, "observed_at": "2026-12-30T02:00:00+00:00",
        "observed_at_source": "local_receipt_time",
    })
    def test_manual_paper_close_uses_current_public_order_book_spread(self, analyze, fetch):
        store = configured_store()
        trade = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 0, "slippage_bps": 0, "spread_bps": 20,
        })
        saved = store.create_paper_trade(trade)
        response = self.client.post(
            f"/api/paper/trades/{saved['id']}/close",
            headers=self.headers,
            json={
                "exit_price": 110,
                "exit_source": "Manual CEO",
                "exit_observed_at": "2026-12-30T02:00:00Z",
            },
        )
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["entry_spread_bps"], 20)
        self.assertEqual(result["exit_spread_bps"], 40)
        self.assertAlmostEqual(result["exit_price"], 109.78)
        self.assertEqual(result["exit_spread_source"], "Binance Spot public order book at manual close")
        self.assertEqual(result["exit_spread_observed_at"], "2026-12-30T02:00:00+00:00")
        self.assertEqual(result["exit_spread_observed_at_source"], "local_receipt_time")
        fetch.assert_called_once_with("BTCUSDT", limit=5)
        analyze.assert_called_once_with({"snapshot_id": 123})

    @patch("central.server.fetch_order_book", side_effect=MarketDataError("book unavailable"))
    def test_manual_paper_close_falls_back_to_entry_spread_if_order_book_unavailable(self, fetch):
        store = configured_store()
        trade = open_paper_trade({
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 0, "slippage_bps": 0, "spread_bps": 20,
        })
        saved = store.create_paper_trade(trade)
        response = self.client.post(
            f"/api/paper/trades/{saved['id']}/close",
            headers=self.headers,
            json={
                "exit_price": 110,
                "exit_source": "Manual CEO",
                "exit_observed_at": "2026-12-30T02:00:00Z",
            },
        )
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["exit_spread_bps"], 20)
        self.assertEqual(result["exit_spread_source"], "entry_spread_fallback")
        fetch.assert_called_once_with("BTCUSDT", limit=5)

    def test_approved_proposal_endpoint_creates_linked_paper_trade_once(self):
        from datetime import timedelta
        store = configured_store()
        now = datetime.now(timezone.utc)
        immutable = {
            "symbol": "BTCUSDT", "interval": "1h",
            "market_data_source": "Binance Spot",
            "source": "Binance public market-data API",
            "observed_at": now.isoformat(),
            "last_candle_close_time": now.isoformat(),
            "reference_price": 100.0,
            "trade_plan": {
                "direction": "long", "entry": 100.0,
                "stop_loss": 95.0, "take_profit": 110.0,
                "invalidation": "Perda do suporte confirmado.",
            },
        }
        digest = hashlib.sha256(json.dumps(
            immutable, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")).hexdigest()
        proposal = store.create_trade_proposal({
            "kind": "trade_proposal", **immutable, "payload_hash": digest,
            "manager_report": "Tese sintética suficientemente longa para o teste.",
            "status": "pending", "expires_at": (now + timedelta(minutes=8)).isoformat(),
        })
        store.decide_trade_proposal(proposal["id"], {
            "status": "approved_pending_simulation_sizing",
            "decided_by": "CEO", "decided_at": now.isoformat(),
            "price_at_approval": 100.0,
        })
        payload = {
            "payload_hash": digest, "equity": 1000, "risk_pct": 1,
            "fee_bps": 10, "slippage_bps": 5, "current_exposure": 0,
            "max_exposure_pct": 100, "daily_loss_used": 0,
            "max_daily_loss_pct": 5,
        }
        with (
            patch("central.server.fetch_order_book", return_value={}),
            patch("central.server.analyze_order_book", return_value={
                "observed_at": now.isoformat(), "mid_price": 100.0, "spread_bps": 2.5,
            }),
            patch("central.server.calculate_long_spot_size", return_value={"quantity": 1.0}),
        ):
            response = self.client.post(
                f"/api/market/proposals/{proposal['id']}/paper-trade",
                json=payload, headers=self.headers,
            )
        self.assertEqual(response.status_code, 201, response.text)
        body = response.json()
        self.assertEqual(body["execution"], "paper_only")
        self.assertEqual(body["trade"]["origin"], "approved_proposal")
        self.assertEqual(body["trade"]["proposal_id"], proposal["id"])
        self.assertEqual(body["trade"]["spread_bps"], 2.5)
        self.assertEqual(store.get_trade_proposal(proposal["id"])["status"], "consumed_simulation")
        self.assertEqual(len(store.list_paper_trades()), 1)
        duplicate = self.client.post(
            f"/api/market/proposals/{proposal['id']}/paper-trade",
            json=payload, headers=self.headers,
        )
        self.assertEqual(duplicate.status_code, 409)
        self.assertEqual(len(store.list_paper_trades()), 1)

    def test_approved_proposal_endpoint_rejects_modified_hash(self):
        from datetime import timedelta
        store = configured_store()
        now = datetime.now(timezone.utc)
        immutable = {
            "symbol": "BTCUSDT", "interval": "1h",
            "market_data_source": "Binance Spot",
            "source": "Binance public market-data API",
            "observed_at": now.isoformat(), "last_candle_close_time": now.isoformat(),
            "reference_price": 100.0,
            "trade_plan": {"direction": "long", "entry": 100.0, "stop_loss": 95.0, "take_profit": 110.0},
        }
        digest = hashlib.sha256(json.dumps(
            immutable, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")).hexdigest()
        proposal = store.create_trade_proposal({
            "kind": "trade_proposal", **immutable, "payload_hash": digest,
            "status": "pending", "expires_at": (now + timedelta(minutes=8)).isoformat(),
        })
        store.decide_trade_proposal(proposal["id"], {
            "status": "approved_pending_simulation_sizing",
            "decided_by": "CEO", "decided_at": now.isoformat(), "price_at_approval": 100.0,
        })
        response = self.client.post(
            f"/api/market/proposals/{proposal['id']}/paper-trade",
            json={"payload_hash": "0" * 64, "equity": 1000, "risk_pct": 1,
                  "fee_bps": 10, "slippage_bps": 5, "current_exposure": 0,
                  "max_exposure_pct": 100, "daily_loss_used": 0, "max_daily_loss_pct": 5},
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 409)
        self.assertEqual(store.list_paper_trades(), [])
        self.assertEqual(store.get_trade_proposal(proposal["id"])["status"], "approved_pending_simulation_sizing")

    def test_manual_csv_import_and_market_analysis_fallback(self):
        payload = manual_csv_payload()
        imported = self.client.post(
            "/api/market/import/csv", json=payload, headers=self.headers
        )
        self.assertEqual(imported.status_code, 200)
        self.assertEqual(imported.json()["source"], "Manual CSV: Quotex")
        self.assertTrue(imported.json()["fresh_for_analysis"])
        listed = self.client.get(
            "/api/market/manual/snapshots?symbol=EURUSD_otc&timeframe=1h",
            headers=self.headers,
        )
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.json()["items"][0]["venue"], "Quotex")
        with patch("central.server.analyze_klines", return_value=market_snapshot()):
            analysis = self.client.get(
                "/api/market/analysis?symbol=EURUSD_otc&interval=1h&limit=100&source=auto",
                headers=self.headers,
            )
        self.assertEqual(analysis.status_code, 200)
        self.assertEqual(analysis.json()["source"], "Manual CSV: Quotex")
        self.assertEqual(analysis.json()["liquidity_status"], "unavailable")
        self.assertIn("CSV", analysis.json()["volume_source"])

    def test_manual_binary_options_feed_never_produces_an_entry_plan(self):
        imported = self.client.post(
            "/api/market/import/csv", json=manual_csv_payload(), headers=self.headers
        )
        self.assertEqual(imported.status_code, 200)
        proposed_review = {
            "manager": {"trade_plan": {"status": "proposta"}, "finding": "proposal"},
            "trade_plan": {"status": "proposta", "direction": "long"},
            "decision": {"stance": "proposta"},
        }
        with (
            patch("central.server.runtime_status", return_value={"configured": True}),
            patch("central.server.analyze_klines", return_value=market_snapshot()),
            patch("central.server.fetch_brazil_macro_snapshot", return_value={"status": "ok"}) as macro_fetch,
            patch("central.server.fetch_global_central_bank_news", return_value={"items": []}) as news_fetch,
            patch("central.server.generate_multi_agent_review", return_value=proposed_review),
        ):
            snapshot, review = _build_market_agent_review("EURUSD_otc", "1h", 100)
        self.assertEqual(snapshot["source"], "Manual CSV: Quotex")
        self.assertEqual(review["trade_plan"]["status"], "analysis_only")
        self.assertFalse(review["binary_options_policy"]["trade_proposal_allowed"])
        self.assertFalse(review["binary_options_policy"]["news_macro_veto"])
        macro_fetch.assert_not_called()
        news_fetch.assert_not_called()
        self.assertEqual(review["manager"]["trade_plan"]["status"], "analysis_only")
        self.assertIn("proposal", review["manager_report"])
        self.assertIn("POLÍTICA DE EXECUÇÃO", review["manager_report"])

    def test_manual_csv_forecast_is_evaluated_from_same_venue_candles(self):
        payload = manual_csv_payload(close_override=1.1030)
        imported = self.client.post(
            "/api/market/import/csv", json=payload, headers=self.headers
        )
        self.assertEqual(imported.status_code, 200)
        now = datetime.now(timezone.utc)
        hour_floor = int(now.timestamp()) // 3600 * 3600
        anchor_open = hour_floor - 3 * 3600
        anchor_close = datetime.fromtimestamp(
            (anchor_open + 3600) - 0.001, timezone.utc
        ).isoformat()
        forecast = {
            "kind": "market_forecast", "symbol": "EURUSD_OTC",
            "market": "Manual feed (Quotex)", "source": "Binance Spot public candles",
            "market_data_source": "Manual CSV: Quotex",
            "interval": "1h", "observed_at": anchor_close,
            "last_candle_close_time": anchor_close, "reference_price": 1.1,
            "decision_status": "proposta", "decision": {"direction": "long"},
            "evaluation_status": "pending",
            "evaluation": {h: {"status": "pending"} for h in ("1h", "4h", "12h", "24h")},
        }
        configured_store().create_market_forecast(forecast)
        response = self.client.post(
            "/api/market/forecasts/evaluate?limit=3", headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["updated"], 1)
        listed = self.client.get("/api/market/forecasts?limit=20", headers=self.headers)
        evaluation = listed.json()["items"][0]["evaluation"]["1h"]
        self.assertEqual(evaluation["status"], "evaluated")
        self.assertEqual(evaluation["source"], "Manual CSV closed candle (Quotex)")
        self.assertEqual(evaluation["market_data_source"], "Manual CSV: Quotex")
        self.assertEqual(evaluation["evaluation_interval"], "1h")
        self.assertIn("performance_summary", listed.json())
        self.assertEqual(listed.json()["performance_summary"]["groups_count"], 1)
        self.assertEqual(listed.json()["performance_summary"]["groups"][0]["sample_status"], "insufficient_sample")
        self.assertIsNone(listed.json()["performance_summary"]["groups"][0]["accuracy_pct"])

    def test_manual_csv_is_used_after_binance_and_mt5_are_unavailable(self):
        payload = manual_csv_payload(symbol="EURUSD")
        imported = self.client.post(
            "/api/market/import/csv", json=payload, headers=self.headers
        )
        self.assertEqual(imported.status_code, 200)
        with (
            patch("central.server.fetch_klines", side_effect=MarketDataError("symbol unavailable")),
            patch("central.server.analyze_klines", return_value=market_snapshot()),
        ):
            response = self.client.get(
                "/api/market/analysis?symbol=EURUSD&interval=1h&limit=100&source=auto",
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["source"], "Manual CSV: Quotex")

    def test_manual_csv_import_rejects_stale_data_and_bad_auth(self):
        payload = manual_csv_payload()
        lines = payload["csv_text"].splitlines()
        shifted = [lines[0]]
        for line in lines[1:]:
            parts = line.split(",")
            parts[0] = str(int(parts[0]) - 24 * 3600)
            shifted.append(",".join(parts))
        stale = {**payload, "csv_text": "\n".join(shifted)}
        bad_auth = self.client.post("/api/market/import/csv", json=payload)
        self.assertEqual(bad_auth.status_code, 401)
        stale_response = self.client.post(
            "/api/market/import/csv", json=stale, headers=self.headers
        )
        self.assertEqual(stale_response.status_code, 422)

    def test_mt5_bridge_requires_a_separate_configured_token(self):
        payload = mt5_payload()
        with patch.dict(os.environ, {"MT5_BRIDGE_TOKEN": ""}, clear=False):
            response = self.client.post(
                "/api/connectors/mt5/snapshot", json=payload,
                headers={"Authorization": "Bearer " + "x" * 48},
            )
        self.assertEqual(response.status_code, 503)

    def test_mt5_bridge_receives_allow_listed_market_snapshot(self):
        bridge_token = "mt5-bridge-test-token-" + "z" * 40
        with patch.dict(os.environ, {"MT5_BRIDGE_TOKEN": bridge_token}, clear=False):
            response = self.client.post(
                "/api/connectors/mt5/snapshot", json=mt5_payload(),
                headers={"Authorization": "Bearer " + bridge_token},
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "received")
        self.assertEqual(response.json()["bars"], 60)
        latest = self.client.get(
            "/api/market/mt5/latest?symbol=EURUSD&timeframe=1h",
            headers=self.headers,
        )
        self.assertEqual(latest.status_code, 200)
        self.assertEqual(latest.json()["bridge_status"], "available")
        self.assertEqual(latest.json()["bar_count"], 60)
        self.assertNotIn("rates", latest.json())

    def test_mt5_bridge_rejects_wrong_token_and_extra_account_fields(self):
        bridge_token = "mt5-bridge-test-token-" + "z" * 40
        with patch.dict(os.environ, {"MT5_BRIDGE_TOKEN": bridge_token}, clear=False):
            wrong = self.client.post(
                "/api/connectors/mt5/snapshot", json=mt5_payload(),
                headers={"Authorization": "Bearer " + "x" * 48},
            )
            extra = self.client.post(
                "/api/connectors/mt5/snapshot",
                json={**mt5_payload(), "account_info": {"balance": 1000}},
                headers={"Authorization": "Bearer " + bridge_token},
            )
        self.assertEqual(wrong.status_code, 401)
        self.assertEqual(extra.status_code, 422)

    def test_mt5_forecast_horizon_is_evaluated_from_local_closed_candles(self):
        now = datetime.now(timezone.utc)
        hour_floor = int(now.timestamp()) // 3600 * 3600
        start = hour_floor - 60 * 3600
        rates = []
        for index in range(60):
            candle_time = start + index * 3600
            close = 103.0 if index == 58 else 100.0
            rates.append({
                "time": candle_time, "open": 100.0,
                "high": max(100.2, close + 0.1), "low": 99.8,
                "close": close, "tick_volume": 100.0 + index,
                "spread": 2, "real_volume": 0.0,
            })
        payload = mt5_payload(now=now, rates=rates)
        configured_store().save_mt5_snapshot(validate_mt5_snapshot(payload))
        anchor_open = hour_floor - 3 * 3600
        anchor_close = datetime.fromtimestamp(
            (anchor_open + 3600) - 0.001, timezone.utc
        ).isoformat()
        forecast = {
            "kind": "market_forecast", "symbol": "EURUSD", "market": "MetaTrader 5",
            "source": "Binance Spot public candles", "market_data_source": "MetaTrader5",
            "interval": "1h", "observed_at": anchor_close, "last_candle_close_time": anchor_close,
            "reference_price": 100.0, "decision_status": "proposta",
            "decision": {"direction": "long"},
            "evaluation_status": "pending",
            "evaluation": {h: {"status": "pending"} for h in ("1h", "4h", "12h", "24h")},
        }
        configured_store().create_market_forecast(forecast)
        response = self.client.post(
            "/api/market/forecasts/evaluate?limit=3", headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["updated"], 1)
        listed = self.client.get("/api/market/forecasts?limit=20", headers=self.headers)
        evaluated = listed.json()["items"][0]["evaluation"]["1h"]
        self.assertEqual(evaluated["status"], "evaluated")
        self.assertEqual(evaluated["source"], "MetaTrader 5 closed candle")
        self.assertEqual(evaluated["market_data_source"], "MetaTrader5")
        self.assertEqual(evaluated["evaluation_interval"], "1h")
        self.assertAlmostEqual(evaluated["return_pct"], 3.0)

    def test_mt5_technical_analysis_accepts_broker_suffix_symbols(self):
        payload = validate_mt5_snapshot(mt5_payload(symbol="EURUSD.a"))
        configured_store().save_mt5_snapshot(payload)
        with (
            patch("central.server.analyze_klines", return_value=market_snapshot()),
        ):
            response = self.client.get(
                "/api/market/analysis?symbol=EURUSD.a&interval=1h&limit=100&source=mt5",
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["market_data_source"], "MetaTrader5")
        self.assertEqual(response.json()["source"], "MetaTrader5 local bridge")

    def test_mt5_snapshot_can_feed_multi_agent_review_when_binance_lacks_symbol(self):
        payload = validate_mt5_snapshot(mt5_payload())
        configured_store().save_mt5_snapshot(payload)
        now = datetime.now(timezone.utc).isoformat()
        analyzed = {
            **market_snapshot(), "symbol": "EURUSD", "interval": "1h",
            "observed_at": now, "last_candle_close_time": now,
        }
        with (
            patch("central.server.runtime_status", return_value={"configured": True}),
            patch("central.server.fetch_klines", side_effect=MarketDataError("symbol not on Binance Spot")),
            patch("central.server.analyze_klines", return_value=analyzed),
            patch("central.server.fetch_brazil_macro_snapshot", return_value={"indicators": {}, "limitations": []}),
            patch("central.server.fetch_global_central_bank_news", return_value={"items": [], "sources": [], "limitations": []}),
            patch("central.server.generate_multi_agent_review", return_value={"workflow": "test"}),
        ):
            snapshot, review = _build_market_agent_review("EURUSD", "1h", 100)
        self.assertEqual(snapshot["market_data_source"], "MetaTrader5")
        self.assertIn("tick_volume", snapshot["volume_source"])
        self.assertEqual(snapshot["liquidity_status"], "partial")
        self.assertEqual(snapshot["mt5_context"]["status"], "available")
        self.assertEqual(snapshot["historical_forecast_feedback"]["status"], "no_matching_evaluated_forecasts")
        self.assertEqual(snapshot["futures_context"]["status"], "unavailable")
        self.assertEqual(review["market_data_source"], "MetaTrader5")

    def test_market_routes_require_ceo_authentication(self):
        response = self.client.get("/api/market/analysis")
        self.assertEqual(response.status_code, 401)

    @patch("central.server.fetch_spot_24h_ticker", return_value={"status": "available", "symbol": "BTCUSDT", "last_price": 101.0, "price_change_pct": 1.0, "quote_volume": 1000.0, "volume_base": 10.0, "trade_count": 10})
    @patch("central.server.analyze_klines", return_value=market_snapshot())
    @patch("central.server.fetch_klines", return_value=[["closed-candle"]])
    def test_market_analysis_route_uses_public_candle_pipeline(self, fetch, analyze, spot_ticker):
        response = self.client.get(
            "/api/market/analysis?symbol=BTCUSDT&interval=1h&limit=100",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["symbol"], "BTCUSDT")
        self.assertEqual(response.json()["spot_24h_ticker"]["status"], "available")
        fetch.assert_called_once_with("BTCUSDT", "1h", 100)
        analyze.assert_called_once()
        spot_ticker.assert_called_once_with("BTCUSDT")

    @patch("central.server.fetch_spot_24h_ticker", return_value={"status": "available", "symbol": "BTCUSDT", "last_price": 101.0, "price_change_pct": 1.0, "quote_volume": 1000.0, "volume_base": 10.0, "trade_count": 10})
    @patch("central.server.fetch_klines", return_value=[["closed-candle"]])
    @patch("central.server.analyze_klines")
    @patch("central.server.fetch_order_book", return_value={"bids": [], "asks": []})
    @patch("central.server.analyze_order_book")
    @patch("central.server._snapshot_freshness_reason", return_value=None)
    def test_market_analysis_optional_liquidity_gate_returns_approved_freshness(
        self, freshness, analyze_book, fetch_book, analyze, fetch, spot_ticker
    ):
        now = datetime.now(timezone.utc)
        snapshot = market_snapshot()
        snapshot["observed_at"] = now.isoformat()
        snapshot["last_candle_close_time"] = datetime.fromtimestamp(
            now.timestamp() - 10, timezone.utc
        ).isoformat()
        analyze.return_value = snapshot
        analyze_book.return_value = {
            "spread_bps": 9.995,
            "depth_side_bias": "equilibrada",
            "observed_at": now.isoformat(),
            "observed_at_source": "local_receipt_time",
            "mid_price": 100.05,
            "best_bid": 100.0,
            "best_ask": 100.1,
            "bid_depth_quote_1pct": 1000.0,
            "ask_depth_quote_1pct": 900.0,
            "depth_imbalance": 100 / 1900,
            "limitations": [],
        }
        response = self.client.get(
            "/api/market/analysis?symbol=BTCUSDT&interval=1h&limit=100&include_liquidity=true",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["freshness_status"], "fresh")
        self.assertLess(payload["freshness_age_seconds"], 60)
        self.assertEqual(payload["liquidity_status"], "available")
        self.assertAlmostEqual(payload["liquidity"]["reference_price_deviation_pct"], 0.05, places=3)
        self.assertEqual(payload["radar_gate"]["status"], "approved")
        self.assertEqual(payload["radar_gate"]["reasons"], [])
        fetch_book.assert_called_once_with("BTCUSDT", limit=20)
        analyze_book.assert_called_once()

    @patch("central.server.fetch_spot_24h_ticker", return_value={"status": "available", "symbol": "BTCUSDT", "last_price": 101.0, "price_change_pct": 1.0, "quote_volume": 1000.0, "volume_base": 10.0, "trade_count": 10})
    @patch("central.server.fetch_global_central_bank_news", return_value={
        "available_sources": 2, "items": [], "sources": [], "limitations": []
    })
    @patch("central.server.fetch_brazil_macro_snapshot", return_value={
        "indicators": {}, "limitations": []
    })
    @patch("central.server.analyze_order_book", return_value={
        "spread_bps": 2.5, "depth_side_bias": "equilibrada",
        "observed_at": "2026-12-27T12:00:10+00:00", "mid_price": 100.0,
        "best_bid": 99.9, "best_ask": 100.1,
        "bid_depth_quote_1pct": 1000, "ask_depth_quote_1pct": 1000,
        "depth_imbalance": 0.0, "limitations": []
    })
    @patch("central.server.fetch_order_book", return_value={"bids": [], "asks": []})
    @patch("central.server.analyze_klines", return_value=market_snapshot())
    @patch("central.server.fetch_klines", return_value=[["closed-candle"]])
    def test_integrated_report_route_consolidates_seven_roles(
        self, fetch, analyze, order_book, analyze_book, macro, news, spot_ticker
    ):
        response = self.client.get(
            "/api/market/report?symbol=BTCUSDT&interval=1h&limit=100",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(len(payload["roles"]), 7)
        self.assertEqual(payload["decision"]["stance"], "sem_sinal_operacional")
        self.assertEqual(payload["decision"]["order_execution"], "disabled")
        self.assertEqual(payload["mode"], "rules_based_read_only")
        self.assertIn("reference_time_gap_seconds", payload["snapshot"]["liquidity"])
        self.assertEqual(payload["snapshot"]["spot_24h_ticker"]["status"], "available")
        spot_ticker.assert_called_once_with("BTCUSDT")
        fetch.assert_called_once()
        analyze.assert_called_once()
        order_book.assert_called_once()
        analyze_book.assert_called_once()
        macro.assert_called_once()
        news.assert_called_once()

    @patch("central.server.run_sma_backtest", return_value={
        "strategy": "SMA20/SMA50 regime long-only",
        "net_return_pct": 0.0,
        "max_drawdown_pct": 0.0,
        "trades": 0,
        "limitations": ["Simulação de teste."],
    })
    @patch("central.server.fetch_klines", return_value=[["closed-candle"]] * 3000)
    def test_backtest_route_validates_and_runs_without_order_execution(self, fetch, backtest):
        response = self.client.post(
            "/api/market/backtest",
            headers=self.headers,
            json={
                "symbol": "BTCUSDT", "interval": "1h", "limit": 3000,
                "initial_capital": 1000, "fee_bps": 10, "slippage_bps": 5, "spread_bps": 20,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["market"], "Binance Spot")
        self.assertEqual(response.json()["market_data_source"], "Binance Spot public klines")
        self.assertEqual(response.json()["requested_closed_candles"], 3000)
        self.assertEqual(response.json()["received_closed_candles"], 3000)
        self.assertEqual(response.json()["historical_data_status"], "complete")
        self.assertEqual(response.json()["historical_pagination"], "backward_endTime")
        self.assertEqual(response.json()["trades"], 0)
        fetch.assert_called_once_with("BTCUSDT", "1h", 3000)
        backtest.assert_called_once()
        self.assertEqual(backtest.call_args.kwargs["spread_bps"], 20)

    @patch("central.server.run_walk_forward_backtest", return_value={
        "method": "expanding_window_walk_forward",
        "folds_count": 1, "folds": [],
        "out_of_sample_compounded_return_pct": 0.0,
    })
    @patch("central.server.fetch_klines", return_value=[["closed-candle"]] * 3000)
    def test_walk_forward_route_passes_explicit_costs_and_windows(self, fetch, walk_forward):
        response = self.client.post(
            "/api/market/backtest/walk-forward",
            headers=self.headers,
            json={
                "symbol": "BTCUSDT", "interval": "1h", "limit": 3000,
                "initial_capital": 1000, "fee_bps": 10,
                "slippage_bps": 5, "spread_bps": 20,
                "train_window": 200, "test_window": 100,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["market"], "Binance Spot")
        self.assertEqual(response.json()["market_data_source"], "Binance Spot public klines")
        self.assertEqual(response.json()["requested_closed_candles"], 3000)
        self.assertEqual(response.json()["received_closed_candles"], 3000)
        self.assertEqual(response.json()["historical_data_status"], "complete")
        self.assertEqual(response.json()["historical_pagination"], "backward_endTime")
        self.assertEqual(response.json()["folds_count"], 1)
        self.assertEqual(walk_forward.call_args.kwargs["spread_bps"], 20)
        self.assertEqual(walk_forward.call_args.kwargs["train_window"], 200)
        self.assertEqual(walk_forward.call_args.kwargs["test_window"], 100)
        fetch.assert_called_once_with("BTCUSDT", "1h", 3000)

    @patch("central.server.run_sma_backtest")
    @patch("central.server.fetch_klines", return_value=[["incomplete"]])
    def test_backtest_refuses_incomplete_history_before_calculation(self, fetch, backtest):
        response = self.client.post(
            "/api/market/backtest",
            headers=self.headers,
            json={"symbol": "BTCUSDT", "interval": "1h", "limit": 3000,
                  "initial_capital": 1000, "fee_bps": 10, "slippage_bps": 5, "spread_bps": 20},
        )
        self.assertEqual(response.status_code, 502)
        self.assertIn("Histórico incompleto", response.json()["detail"])
        backtest.assert_not_called()

    @patch("central.server.run_sma_backtest", return_value={"trades": 0, "limitations": []})
    @patch("central.server.fetch_kraken_spot_ohlc")
    def test_kraken_spot_backtest_uses_only_kraken_closed_candles(self, fetch, backtest):
        candles = [[index * 3600000, "100", "101", "99", "100", "10", index * 3600000 + 3599999]
                   for index in range(100)]
        fetch.return_value = (candles, {
            "source": "Kraken Spot public OHLC endpoint",
            "limitations": ["Taker-buy volume unavailable."],
        })
        response = self.client.post(
            "/api/market/backtest", headers=self.headers,
            json={"symbol": "XBTUSD", "interval": "1h", "source": "kraken_spot",
                  "limit": 100, "initial_capital": 1000, "fee_bps": 10,
                  "slippage_bps": 5, "spread_bps": 20},
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["market"], "Kraken Spot")
        self.assertEqual(response.json()["market_data_source"], "Kraken Spot public OHLC endpoint")
        self.assertEqual(response.json()["historical_pagination"], "kraken_single_response_max_500")
        self.assertEqual(response.json()["source_limitations"], ["Taker-buy volume unavailable."])
        fetch.assert_called_once_with("XBTUSD", "1h", 100)
        backtest.assert_called_once()
        self.assertEqual(backtest.call_args.args[0], candles)

    @patch("central.server.run_walk_forward_backtest", return_value={
        "method": "expanding_window_walk_forward", "folds_count": 1, "folds": [],
    })
    @patch("central.server.fetch_kraken_spot_ohlc")
    def test_kraken_spot_walk_forward_uses_explicit_venue_and_preserves_limitations(self, fetch, walk_forward):
        candles = [[index * 3600000, "100", "101", "99", "100", "10", index * 3600000 + 3599999]
                   for index in range(300)]
        fetch.return_value = (candles, {
            "source": "Kraken Spot public OHLC endpoint",
            "limitations": ["No taker-buy volume."],
        })
        response = self.client.post(
            "/api/market/backtest/walk-forward", headers=self.headers,
            json={"symbol": "XBTUSD", "interval": "1h", "source": "kraken_spot",
                  "limit": 300, "initial_capital": 1000, "fee_bps": 10,
                  "slippage_bps": 5, "spread_bps": 20, "train_window": 200, "test_window": 100},
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["market"], "Kraken Spot")
        self.assertEqual(response.json()["market_data_source"], "Kraken Spot public OHLC endpoint")
        self.assertEqual(response.json()["source_limitations"], ["No taker-buy volume."])
        fetch.assert_called_once_with("XBTUSD", "1h", 300)
        walk_forward.assert_called_once()
        self.assertEqual(walk_forward.call_args.args[0], candles)

    @patch("central.server.run_sma_backtest", return_value={"trades": 3, "net_return_pct": 1.2})
    @patch("central.server.fetch_okx_spot_ohlc")
    def test_okx_spot_backtest_uses_only_okx_closed_candles_and_metadata(self, fetch, backtest):
        candles = [[index * 3600000, "100", "101", "99", "100", "10", index * 3600000 + 3599999]
                   for index in range(100)]
        fetch.return_value = (candles, {
            "source": "OKX public history-candles endpoint",
            "limitations": ["Taker-buy volume unavailable.", "Spread is an explicit assumption."],
        })
        with patch("central.server.fetch_klines") as fetch_binance:
            response = self.client.post(
                "/api/market/backtest", headers=self.headers,
                json={"symbol": "BTC-USDT", "interval": "1h", "source": "okx_spot",
                      "limit": 100, "initial_capital": 1000, "fee_bps": 10,
                      "slippage_bps": 5, "spread_bps": 20},
            )
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(body["market"], "OKX Spot")
        self.assertEqual(body["market_data_source"], "OKX public history-candles endpoint")
        self.assertEqual(body["historical_pagination"], "okx_backward_after_pagination_max_3000")
        self.assertEqual(body["source_limitations"], ["Taker-buy volume unavailable.", "Spread is an explicit assumption."])
        fetch.assert_called_once_with("BTC-USDT", "1h", 100)
        backtest.assert_called_once()
        self.assertEqual(backtest.call_args.args[0], candles)
        fetch_binance.assert_not_called()

    @patch("central.server.run_walk_forward_backtest", return_value={
        "method": "expanding_window_walk_forward", "folds_count": 1, "folds": [],
    })
    @patch("central.server.fetch_okx_spot_ohlc")
    def test_okx_spot_walk_forward_uses_explicit_venue_and_preserves_limitations(self, fetch, walk_forward):
        candles = [[index * 3600000, "100", "101", "99", "100", "10", index * 3600000 + 3599999]
                   for index in range(300)]
        fetch.return_value = (candles, {
            "source": "OKX public history-candles endpoint",
            "limitations": ["Taker-buy volume unavailable."],
        })
        with patch("central.server.fetch_klines") as fetch_binance:
            response = self.client.post(
                "/api/market/backtest/walk-forward", headers=self.headers,
                json={"symbol": "BTC-USDT", "interval": "1h", "source": "okx_spot",
                      "limit": 300, "initial_capital": 1000, "fee_bps": 10,
                      "slippage_bps": 5, "spread_bps": 20, "train_window": 200, "test_window": 100},
            )
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(body["market"], "OKX Spot")
        self.assertEqual(body["market_data_source"], "OKX public history-candles endpoint")
        self.assertEqual(body["historical_pagination"], "okx_backward_after_pagination_max_3000")
        self.assertEqual(body["source_limitations"], ["Taker-buy volume unavailable."])
        fetch.assert_called_once_with("BTC-USDT", "1h", 300)
        walk_forward.assert_called_once()
        self.assertEqual(walk_forward.call_args.args[0], candles)
        fetch_binance.assert_not_called()

    @patch("central.server.fetch_okx_spot_ohlc", side_effect=MarketDataError("OKX indisponível"))
    @patch("central.server.fetch_klines")
    def test_okx_backtest_failure_never_falls_back_to_binance(self, fetch_binance, fetch_okx):
        response = self.client.post(
            "/api/market/backtest", headers=self.headers,
            json={"symbol": "BTC-USDT", "interval": "1h", "source": "okx_spot",
                  "limit": 100, "initial_capital": 1000, "fee_bps": 10,
                  "slippage_bps": 5, "spread_bps": 20},
        )
        self.assertEqual(response.status_code, 502)
        self.assertIn("OKX indisponível", response.json()["detail"])
        fetch_okx.assert_called_once_with("BTC-USDT", "1h", 100)
        fetch_binance.assert_not_called()

    def test_kraken_backtest_rejects_history_above_adapter_limit(self):
        response = self.client.post(
            "/api/market/backtest", headers=self.headers,
            json={"symbol": "XBTUSD", "interval": "1h", "source": "kraken_spot",
                  "limit": 501, "initial_capital": 1000, "fee_bps": 10,
                  "slippage_bps": 5, "spread_bps": 20},
        )
        self.assertEqual(response.status_code, 422)
        self.assertIn("no máximo 500", response.json()["detail"])

    def test_backtest_routes_reject_more_than_3000_closed_candles(self):
        payload = {
            "symbol": "BTCUSDT", "interval": "1h", "limit": 3001,
            "initial_capital": 1000, "fee_bps": 10, "slippage_bps": 5, "spread_bps": 20,
        }
        response = self.client.post("/api/market/backtest", headers=self.headers, json=payload)
        self.assertEqual(response.status_code, 422)
        payload.update({"train_window": 200, "test_window": 100})
        response = self.client.post("/api/market/backtest/walk-forward", headers=self.headers, json=payload)
        self.assertEqual(response.status_code, 422)

    @patch("central.server.fetch_klines", return_value=[["open", "high", "low", "close", "volume", "close_time", str(int(__import__("time").time() * 1000))], ["open", "high", "low", "close", "volume", "close_time", str(int(__import__("time").time() * 1000))]])
    @patch("central.server.fetch_futures_context", return_value={
        "status": "partial", "mark_price": 100.0, "open_interest_contracts": None,
    })
    @patch("central.server.fetch_options_context", return_value={
        "status": "available", "active_contract_count": 12, "selected_contract_count": 1,
    })
    def test_connector_status_checks_public_feeds_without_private_margin_access(
        self, options, futures, spot
    ):
        response = self.client.get("/api/connectors/status?symbol=BTCUSDT", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        platforms = {item["id"]: item for item in response.json()["platforms"]}
        self.assertEqual(platforms["binance_spot"]["status"], "available")
        self.assertEqual(platforms["binance_spot"]["freshness_status"], "fresh")
        self.assertIsNotNone(platforms["binance_spot"]["feed_observed_at"])
        self.assertEqual(platforms["binance_futures"]["status"], "partial")
        self.assertTrue(platforms["binance_futures"]["mark_price_available"])
        self.assertEqual(platforms["binance_options"]["status"], "available")
        self.assertEqual(platforms["binance_options"]["active_contract_count"], 12)
        self.assertEqual(platforms["binance_margin"]["status"], "not_checked")
        self.assertEqual(platforms["mt5"]["status"], "not_seen")
        self.assertEqual(platforms["iq_option"]["status"], "manual_csv_only")
        self.assertEqual(platforms["quotex"]["status"], "manual_csv_only")
        self.assertTrue(all(item["execution_enabled"] is False for item in platforms.values()))
        spot.assert_called_once_with("BTCUSDT", "1h", 60)
        futures.assert_called_once_with("BTCUSDT")
        options.assert_called_once_with("BTCUSDT", 1)

    @patch("central.server.fetch_klines", return_value=[
        ["open", "high", "low", "close", "volume", "close_time",
         str(int((__import__("time").time() - 3 * 3600) * 1000))],
        ["open", "high", "low", "close", "volume", "close_time",
         str(int((__import__("time").time() - 3 * 3600) * 1000))],
    ])
    @patch("central.server.fetch_futures_context", return_value={"status": "available"})
    @patch("central.server.fetch_options_context", return_value={"status": "available"})
    def test_connector_status_marks_old_spot_candle_stale(self, options, futures, spot):
        response = self.client.get("/api/connectors/status?symbol=BTCUSDT", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        spot_status = next(x for x in response.json()["platforms"] if x["id"] == "binance_spot")
        self.assertEqual(spot_status["status"], "stale")
        self.assertEqual(spot_status["freshness_status"], "stale")
        self.assertGreater(spot_status["freshness_age_seconds"], 7200)

    def test_connector_status_rejects_invalid_symbol_before_network_checks(self):
        response = self.client.get("/api/connectors/status?symbol=BTC/USDT", headers=self.headers)
        self.assertEqual(response.status_code, 422)

    @patch("central.server.fetch_margin_context", return_value={
        "status": "available", "symbol": "BTCUSDT",
        "market": "Binance Cross Margin", "cross_margin_pair_available": True,
        "margin_price_index": 100.0, "limitations": [],
    })
    @patch("central.server.fetch_options_context", return_value={
        "status": "available", "underlying": "BTCUSDT",
        "market": "Binance Options", "contracts": [], "limitations": [],
    })
    @patch("central.server.fetch_futures_context", return_value={
        "status": "available", "symbol": "BTCUSDT",
        "market": "Binance USD-M Futures", "mark_price": 100.2,
        "index_price": 100.0, "last_funding_rate": 0.0001,
        "open_interest_contracts": 10.0, "limitations": [],
    })
    @patch("central.server.generate_multi_agent_review", return_value={
        "workflow": "independent_llm_multi_agent_review_v1",
        "provider": "Groq", "model": "test-model",
        "roles": [{"agent": "Teste", "status": "concluído", "finding": "Somente teste."}],
        "completed": 1, "total": 1,
        "decision": {"stance": "sem_sinal_operacional", "order_execution": "disabled"},
        "limitations": [],
    })
    @patch("central.server.runtime_status", return_value={
        "configured": True, "provider": "Groq", "model": "test-model"
    })
    @patch("central.server.fetch_global_central_bank_news", return_value={
        "available_sources": 0, "items": [], "sources": [], "limitations": []
    })
    @patch("central.server.fetch_brazil_macro_snapshot", return_value={
        "indicators": {}, "limitations": []
    })
    @patch("central.server.analyze_order_book", return_value={
        "spread_bps": 2.5, "depth_side_bias": "equilibrada",
        "observed_at": "2026-12-27T12:00:10+00:00", "mid_price": 100.0,
        "best_bid": 99.9, "best_ask": 100.1,
        "bid_depth_quote_1pct": 1000, "ask_depth_quote_1pct": 1000,
        "depth_imbalance": 0.0, "limitations": []
    })
    @patch("central.server.fetch_order_book", return_value={"bids": [], "asks": []})
    @patch("central.server.analyze_klines", return_value=market_snapshot())
    @patch("central.server.fetch_klines", return_value=[["closed-candle"]])
    def test_llm_agent_route_passes_public_context_and_keeps_execution_disabled(
        self, fetch, analyze, order_book, analyze_book, macro, news, status, review, futures, options, margin
    ):
        response = self.client.get(
            "/api/market/agents?symbol=BTCUSDT&interval=1h&limit=100",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["provider"], "Groq")
        self.assertEqual(payload["decision"]["order_execution"], "disabled")
        self.assertIn("reference_time_gap_seconds", review.call_args.args[0]["liquidity"])
        self.assertEqual(review.call_args.args[0]["futures_context"]["market"], "Binance USD-M Futures")
        futures.assert_called_once_with("BTCUSDT")
        self.assertEqual(review.call_args.args[0]["options_context"]["market"], "Binance Options")
        options.assert_called_once_with("BTCUSDT")
        self.assertEqual(review.call_args.args[0]["margin_context"]["market"], "Binance Cross Margin")
        margin.assert_called_once_with("BTCUSDT")
        fetch.assert_called_once()
        analyze.assert_called_once()
        order_book.assert_called_once()
        analyze_book.assert_called_once()
        macro.assert_called_once()
        news.assert_called_once()
        review.assert_called_once()
        history = self.client.get("/api/market/forecasts?limit=10", headers=self.headers)
        self.assertEqual(history.status_code, 200)
        self.assertEqual(history.json()["total_count"], 1)
        self.assertEqual(history.json()["items"][0]["symbol"], "BTCUSDT")


    @patch("central.server._build_market_agent_review")
    def test_post_agent_route_persists_forecast_and_get_lists_it(self, build_review):
        specialists = [
            {"agent": "Analista de Mercado", "group": "Análise primária",
             "status": "concluído", "latency_ms": 100, "finding": "Evidência de teste."},
            {"agent": "Revisor Cético e de Risco", "group": "Auditoria independente",
             "status": "concluído", "latency_ms": 100, "finding": "Auditoria de teste."},
        ]
        plan = {
            "status": "proposta", "direction": "long", "entry": 101, "reference_price": 100,
            "stop_loss": 98, "take_profit": 107, "risk_reward": 2.0,
            "reason": "Estrutura validada.", "invalidation": "Perda do suporte.",
        }
        manager = {
            "agent": "Gerente-Geral • Orquestrador", "status": "concluído",
            "trade_plan": plan,
        }
        review = {
            "provider": "Groq", "model": "test-model", "workflow": "test",
            "manager": manager, "trade_plan": plan, "roles": specialists + [manager],
            "independent_validation": {"status": "passed", "checks_passed": 10, "checks_failed": 0},
            "reviewer_gate": {"status": "clear"}, "synthesis_gate": {"status": "clear"},
            "completed": 3, "total": 3, "decision": {"order_execution": "disabled"},
        }
        build_review.return_value = (market_snapshot(), review)
        response = self.client.post(
            "/api/market/agents?symbol=BTCUSDT&interval=1h&limit=100",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["forecast_record"]["decision_status"], "proposta")
        self.assertTrue(response.json()["forecast_record"]["id"])
        listed = self.client.get("/api/market/forecasts?limit=10", headers=self.headers)
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.json()["summary"]["total"], 1)
        self.assertEqual(listed.json()["summary"]["proposals"], 1)
        self.assertEqual(listed.json()["items"][0]["decision"]["entry"], 101.0)
        build_review.assert_called_once_with("BTCUSDT", "1h", 100, source="binance_spot", venue=None)

    @patch("central.server.evaluate_market_forecast")
    def test_forecast_evaluation_route_updates_only_the_journal(self, evaluate):
        from central.server import configured_store
        data = {
            "kind": "market_forecast", "symbol": "BTCUSDT", "interval": "1h",
            "observed_at": "2026-12-27T12:00:00+00:00", "reference_price": 100.0,
            "decision_status": "sem_entrada", "evaluation_status": "pending",
            "decision": {"direction": None},
            "evaluation": {"1h": {"status": "pending"}},
        }
        created = configured_store().create_market_forecast(data)
        evaluated = {**data, "evaluation_status": "completed",
                     "evaluation": {"1h": {"status": "evaluated", "return_pct": 1.0}}}
        evaluate.return_value = evaluated
        response = self.client.post("/api/market/forecasts/evaluate?limit=3", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["updated"], 1)
        listed = self.client.get("/api/market/forecasts?limit=20", headers=self.headers)
        self.assertEqual(listed.json()["items"][0]["evaluation_status"], "completed")
        self.assertEqual(listed.json()["items"][0]["id"], created["id"])

    @patch("central.server.evaluate_market_forecast")
    def test_evaluation_skips_newest_immature_forecasts_to_process_older_matured_one(self, evaluate):
        from datetime import datetime, timedelta, timezone
        from central.server import configured_store
        store = configured_store()
        now = datetime.now(timezone.utc)
        old = {
            "kind": "market_forecast", "symbol": "BTCUSDT", "interval": "1h",
            "observed_at": (now - timedelta(hours=2)).isoformat(),
            "reference_price": 100.0, "decision_status": "sem_entrada",
            "evaluation_status": "pending", "decision": {"direction": None},
            "evaluation": {h: {"status": "pending"} for h in ("1h", "4h", "12h", "24h")},
        }
        old_created = store.create_market_forecast(old)
        for _ in range(3):
            recent = {**old, "observed_at": (now - timedelta(minutes=20)).isoformat()}
            store.create_market_forecast(recent)
        evaluate.side_effect = lambda item: item
        response = self.client.post("/api/market/forecasts/evaluate?limit=3", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["checked"], 1)
        self.assertEqual(evaluate.call_args.args[0]["id"], old_created["id"])

    @patch("central.server.evaluate_market_forecast")
    def test_forecast_evaluation_cursor_persists_and_reaches_records_beyond_first_500(self, evaluate):
        from datetime import datetime, timedelta, timezone
        import time
        from central.server import configured_store
        store = configured_store()
        now = datetime.now(timezone.utc)
        immature = {
            "kind": "market_forecast", "symbol": "BTCUSDT", "interval": "1h",
            "observed_at": (now - timedelta(minutes=20)).isoformat(),
            "reference_price": 100.0, "decision_status": "sem_entrada",
            "evaluation_status": "pending", "decision": {"direction": None},
            "evaluation": {h: {"status": "pending"} for h in ("1h", "4h", "12h", "24h")},
        }
        for index in range(500):
            store.create_market_forecast({**immature, "symbol": f"BTCUSDT{index}"})
        time.sleep(0.002)
        mature = {
            **immature,
            "symbol": "ETHUSDT",
            "observed_at": (now - timedelta(hours=2)).isoformat(),
        }
        last_record = store.create_market_forecast(mature)
        evaluate.side_effect = lambda item: item

        first = self.client.post("/api/market/forecasts/evaluate?limit=3", headers=self.headers)
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.json()["checked"], 0)
        self.assertEqual(first.json()["scan_offset"], 0)
        self.assertEqual(first.json()["next_offset"], 500)
        self.assertTrue(first.json()["cursor_persisted"])
        self.assertEqual(
            store.get_runtime_state("market_forecast_evaluation_v1")["offset"], 500
        )

        # A second request has no client cursor parameter: the backend resumes from
        # its persisted state, as it would after a browser reload or a new session.
        second = self.client.post("/api/market/forecasts/evaluate?limit=3", headers=self.headers)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.json()["scan_offset"], 500)
        self.assertEqual(second.json()["checked"], 1)
        self.assertEqual(second.json()["next_offset"], 0)
        self.assertEqual(evaluate.call_args.args[0]["id"], last_record["id"])

    def test_forecast_evaluation_route_requires_ceo_authentication(self):
        response = self.client.post("/api/market/forecasts/evaluate")
        self.assertEqual(response.status_code, 401)

    @patch("central.server.fetch_futures_context", return_value={
        "status": "available", "symbol": "BTCUSDT", "market": "Binance USD-M Futures",
        "mark_price": 100.2, "index_price": 100.0, "last_funding_rate": 0.0001,
        "open_interest_contracts": 10.0, "limitations": [], "execution": "disabled",
    })
    def test_futures_context_route_is_public_data_only_and_authenticated(self, fetch):
        response = self.client.get("/api/market/futures?symbol=BTCUSDT", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["market"], "Binance USD-M Futures")
        self.assertEqual(response.json()["execution"], "disabled")
        fetch.assert_called_once_with("BTCUSDT")

    @patch("central.server.fetch_options_context", return_value={
        "status": "available", "underlying": "BTCUSDT",
        "market": "Binance Options", "underlying_index_price": 100.0,
        "active_contract_count": 40, "selected_contract_count": 6,
        "contracts": [], "limitations": [], "execution": "disabled",
    })
    def test_options_context_route_is_authenticated_and_read_only(self, fetch):
        response = self.client.get("/api/market/options?underlying=BTCUSDT", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["market"], "Binance Options")
        self.assertEqual(response.json()["execution"], "disabled")
        fetch.assert_called_once_with("BTCUSDT")

    @patch("central.server.fetch_margin_context", return_value={
        "status": "available", "symbol": "BTCUSDT", "market": "Binance Cross Margin",
        "cross_margin_pair_available": True, "buy_allowed_by_pair": True,
        "sell_allowed_by_pair": True, "margin_price_index": 100.0,
        "limitations": [], "execution": "disabled",
    })
    def test_margin_context_route_is_authenticated_and_read_only(self, fetch):
        response = self.client.get("/api/market/margin?symbol=BTCUSDT", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["market"], "Binance Cross Margin")
        self.assertEqual(response.json()["execution"], "disabled")
        fetch.assert_called_once_with("BTCUSDT")

    def test_market_forecast_history_endpoint_paginates_and_reports_total(self):
        store = configured_store()
        for index in range(3):
            store.create_market_forecast({
                "kind": "market_forecast", "symbol": f"BTCUSDT{index}", "interval": "1h",
                "decision_status": "sem_entrada", "evaluation_status": "pending", "evaluation": {},
            })
        first = self.client.get(
            "/api/market/forecasts?limit=2&offset=0", headers=self.headers
        )
        second = self.client.get(
            "/api/market/forecasts?limit=2&offset=2", headers=self.headers
        )
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.json()["total_count"], 3)
        self.assertTrue(first.json()["has_more"])
        self.assertFalse(second.json()["has_more"])
        self.assertEqual(len(first.json()["items"]), 2)
        self.assertEqual(len(second.json()["items"]), 1)
        self.assertEqual(first.json()["summary"]["window_records"], 3)

    def test_market_forecast_history_requires_ceo_authentication(self):
        response = self.client.get("/api/market/forecasts")
        self.assertEqual(response.status_code, 401)
        response = self.client.post("/api/market/agents")
        self.assertEqual(response.status_code, 401)



    def test_market_analysis_defaults_to_binance_spot_without_implicit_fallback(self):
        with (
            patch("central.server.fetch_klines", side_effect=MarketDataError("Spot indisponível")),
            patch("central.server.configured_store") as store,
        ):
            response = self.client.get(
                "/api/market/analysis?symbol=BTCUSDT&interval=1h&limit=100",
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 502)
        self.assertIn("Spot indisponível", response.json()["detail"])
        store.return_value.get_mt5_snapshot.assert_not_called()

    def test_explicit_mt5_source_does_not_fall_back_to_binance(self):
        payload = validate_mt5_snapshot(mt5_payload())
        configured_store().save_mt5_snapshot(payload)
        with (
            patch("central.server.fetch_klines", side_effect=AssertionError("Binance must not be queried")),
            patch("central.server.analyze_klines", return_value=market_snapshot()),
        ):
            response = self.client.get(
                "/api/market/analysis?symbol=EURUSD&interval=1h&limit=100&source=mt5",
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["market_data_source"], "MetaTrader5")

    def test_explicit_manual_csv_source_selects_exact_venue(self):
        for venue in ("IQ Option", "Quotex"):
            imported = self.client.post(
                "/api/market/import/csv",
                json=manual_csv_payload(venue=venue, symbol="EURUSD"),
                headers=self.headers,
            )
            self.assertEqual(imported.status_code, 200, imported.text)
        with (
            patch("central.server.fetch_klines", side_effect=AssertionError("Manual CSV must not query Binance")),
            patch("central.server.analyze_klines", return_value=market_snapshot()),
        ):
            response = self.client.get(
                "/api/market/analysis?symbol=EURUSD&interval=1h&limit=100&source=manual_csv&venue=Quotex",
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["source"], "Manual CSV: Quotex")

    def test_explicit_manual_source_requires_valid_venue_and_source_mode(self):
        missing_venue = self.client.get(
            "/api/market/analysis?symbol=EURUSD&interval=1h&source=manual_csv",
            headers=self.headers,
        )
        invalid_source = self.client.get(
            "/api/market/analysis?symbol=BTCUSDT&interval=1h&source=unofficial_api",
            headers=self.headers,
        )
        self.assertEqual(missing_venue.status_code, 422)
        self.assertEqual(invalid_source.status_code, 422)

    def test_mt5_multi_agent_review_is_analysis_only_until_its_paper_workflow_exists(self):
        payload = validate_mt5_snapshot(mt5_payload())
        configured_store().save_mt5_snapshot(payload)
        now = datetime.now(timezone.utc).isoformat()
        analyzed = {
            **market_snapshot(), "symbol": "EURUSD", "interval": "1h",
            "observed_at": now, "last_candle_close_time": now,
        }
        proposed = {
            "manager": {"trade_plan": {"status": "proposta"}, "finding": "Análise de teste."},
            "manager_report": "Relatório de teste.",
            "trade_plan": {"status": "proposta", "direction": "long"},
        }
        with (
            patch("central.server.runtime_status", return_value={"configured": True}),
            patch("central.server.fetch_klines", side_effect=AssertionError("Explicit MT5 must not query Binance")),
            patch("central.server.analyze_klines", return_value=analyzed),
            patch("central.server.fetch_brazil_macro_snapshot", return_value={"indicators": {}, "limitations": []}),
            patch("central.server.fetch_global_central_bank_news", return_value={"items": [], "sources": [], "limitations": []}),
            patch("central.server.generate_multi_agent_review", return_value=proposed),
        ):
            snapshot, review = _build_market_agent_review("EURUSD", "1h", 100, source="mt5")
        self.assertEqual(snapshot["market_data_source"], "MetaTrader5")
        self.assertEqual(review["trade_plan"]["status"], "sem_entrada")
        self.assertFalse(review["platform_policy"]["trade_proposal_allowed"])
        self.assertEqual(review["manual_signal"]["status"], "manual_only")
        self.assertEqual(review["manual_signal"]["source"], "MetaTrader5")


    @patch("central.server._build_market_agent_review")
    def test_agent_review_route_passes_selected_manual_venue(self, build_review):
        build_review.return_value = ({}, {"market_data_source": "Manual CSV: Quotex"})
        response = self.client.get(
            "/api/market/agents?symbol=EURUSD-OTC&interval=1h&limit=100&source=manual_csv&venue=Quotex",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200, response.text)
        build_review.assert_called_once_with(
            "EURUSD-OTC", "1h", 100, source="manual_csv", venue="Quotex"
        )


    @patch("central.server._build_market_agent_review")
    def test_analysis_only_source_persists_forecast_without_creating_proposal(self, build_review):
        snapshot = {
            **market_snapshot(), "symbol": "EURUSD", "market": "MetaTrader 5",
            "source": "MetaTrader5 local bridge",
        }
        review = {
            "manager": {"agent": "Gerente-Geral", "status": "concluído"},
            "trade_plan": {"status": "sem_entrada", "reason": "Fonte em modo informativo."},
            "manual_signal": {"status": "manual_only", "direction": "long"},
            "market_data_source": "MetaTrader5",
            "roles": [],
        }
        build_review.return_value = (snapshot, review)
        response = self.client.post(
            "/api/market/agents?symbol=EURUSD&interval=1h&limit=100&source=mt5",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertNotIn("proposal_record", response.json())
        self.assertEqual(configured_store().list_trade_proposals(limit=10), [])
        self.assertEqual(len(configured_store().list_market_forecasts(limit=10)), 1)


    def test_kraken_spot_analysis_uses_explicit_closed_ohlc_source_without_binance_fallback(self):
        from datetime import timedelta
        now = datetime.now(timezone.utc)
        analyzed = {
            **market_snapshot(), "symbol": "XBTUSD", "market": "Kraken Spot",
            "observed_at": now.isoformat(),
            "last_candle_close_time": (now - timedelta(minutes=1)).isoformat(),
        }
        candles = [[int(now.timestamp() * 1000) - i * 3_600_000, "100", "101", "99", "100", "12", 0]
                   for i in range(60)]
        meta = {
            "venue": "kraken", "market": "Kraken Spot", "source": "Kraken Spot public OHLC endpoint",
            "volume_semantics": "source_reported_base_asset_trade_volume",
            "taker_buy_volume": "unavailable_from_public_OHLC",
            "latest_closed_candle_trade_count": 10, "latest_closed_candle_vwap": 100.0,
            "limitations": ["Kraken public OHLC limitations."], "execution": "disabled",
        }
        with (
            patch("central.server.fetch_kraken_spot_ohlc", return_value=(candles, meta)) as fetch_kraken,
            patch("central.server.fetch_klines") as fetch_binance,
            patch("central.server.analyze_klines", return_value=analyzed),
            patch("central.server._snapshot_freshness_reason", return_value=None),
        ):
            response = self.client.get(
                "/api/market/analysis?symbol=XBTUSD&interval=1h&limit=60&source=kraken_spot",
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertEqual(payload["market_data_source"], "Kraken Spot")
        self.assertEqual(payload["market"], "Kraken Spot")
        self.assertEqual(payload["source"], "Kraken Spot public OHLC API")
        self.assertEqual(payload["kraken_ohlc_context"]["venue"], "kraken")
        self.assertIn("taker-buy volume", " ".join(payload["limitations"]))
        self.assertEqual(payload["volume_source_semantics"], "source_reported_volume")
        fetch_kraken.assert_called_once_with("XBTUSD", "1h", 60)
        fetch_binance.assert_not_called()

    def test_kraken_spot_analysis_can_attach_venue_specific_public_order_book(self):
        from datetime import timedelta
        now = datetime.now(timezone.utc)
        analyzed = {
            **market_snapshot(), "symbol": "XBTUSD", "market": "Kraken Spot",
            "observed_at": now.isoformat(),
            "last_candle_close_time": (now - timedelta(minutes=1)).isoformat(),
        }
        candles = [[int(now.timestamp() * 1000) - i * 3_600_000, "100", "101", "99", "100", "12", 0]
                   for i in range(60)]
        meta = {"venue": "kraken", "market": "Kraken Spot", "limitations": [], "execution": "disabled"}
        book = {
            "status": "available", "venue": "kraken", "best_bid": 99.9, "best_ask": 100.1,
            "mid_price": 100.0, "spread_bps": 20.0,
            "bid_depth_quote_1pct": 1000.0, "ask_depth_quote_1pct": 900.0,
            "depth_imbalance": 100 / 1900, "observed_at": now.isoformat(),
            "observed_at_source": "local_receipt_time", "source": "Kraken Spot public order book", "limitations": [],
        }
        context = {"status": "available", "venue": "kraken", "order_book": book, "ticker_24h": None}
        with (
            patch("central.server.fetch_kraken_spot_ohlc", return_value=(candles, meta)),
            patch("central.server.fetch_kraken_spot_context", return_value=context) as fetch_context,
            patch("central.server.analyze_klines", return_value=analyzed),
            patch("central.server._snapshot_freshness_reason", return_value=None),
            patch("central.server.evaluate_radar_data_gates", return_value={"status": "approved", "reasons": []}),
        ):
            response = self.client.get(
                "/api/market/analysis?symbol=XBTUSD&interval=1h&limit=60&source=kraken_spot&include_liquidity=true",
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertEqual(payload["kraken_context"]["venue"], "kraken")
        self.assertEqual(payload["liquidity_status"], "available")
        self.assertEqual(payload["liquidity"]["source"], "Kraken Spot public order book")
        self.assertEqual(payload["radar_gate"]["status"], "approved")
        fetch_context.assert_called_once_with("XBTUSD")

    def test_kraken_spot_failure_does_not_fallback_to_binance(self):
        with (
            patch("central.server.fetch_kraken_spot_ohlc", side_effect=MarketDataError("Kraken unavailable")),
            patch("central.server.fetch_klines") as fetch_binance,
        ):
            response = self.client.get(
                "/api/market/analysis?symbol=XBTUSD&interval=1h&limit=60&source=kraken_spot",
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 502)
        self.assertIn("Kraken unavailable", response.json()["detail"])
        fetch_binance.assert_not_called()

    def test_kraken_spot_multi_agent_review_keeps_venue_and_blocks_paper_trade(self):
        from datetime import timedelta
        now = datetime.now(timezone.utc)
        analyzed = {
            **market_snapshot(), "symbol": "XBTUSD", "market": "Kraken Spot",
            "observed_at": now.isoformat(),
            "last_candle_close_time": (now - timedelta(minutes=1)).isoformat(),
        }
        candles = [[int(now.timestamp() * 1000) - i * 3_600_000, "100", "101", "99", "100", "12", 0]
                   for i in range(60)]
        meta = {"venue": "kraken", "market": "Kraken Spot", "limitations": ["no taker-buy"]}
        book = {
            "status": "available", "venue": "kraken", "best_bid": 99.9, "best_ask": 100.1,
            "mid_price": 100.0, "spread_bps": 20.0, "bid_depth_quote_1pct": 1000.0,
            "ask_depth_quote_1pct": 900.0, "depth_imbalance": 100 / 1900,
            "observed_at": now.isoformat(), "observed_at_source": "local_receipt_time",
            "limitations": [],
        }
        with (
            patch("central.server.runtime_status", return_value={"configured": True}),
            patch("central.server._load_market_candles", return_value=("XBTUSD", "1h", 100, candles, "Kraken Spot", meta)),
            patch("central.server.analyze_klines", return_value=analyzed),
            patch("central.server.fetch_kraken_spot_context", return_value={"status": "available", "venue": "kraken", "order_book": book}),
            patch("central.server.fetch_order_book") as fetch_binance_book,
            patch("central.server.fetch_klines") as fetch_binance_candles,
            patch("central.server.fetch_brazil_macro_snapshot", return_value={"indicators": {}, "limitations": []}),
            patch("central.server.fetch_global_central_bank_news", return_value={"items": [], "sources": [], "limitations": []}),
            patch("central.server.fetch_economic_calendar", return_value={"status": "available", "events": [], "sources": [], "limitations": []}),
            patch("central.server.generate_multi_agent_review", return_value={
                "trade_plan": {"status": "proposta", "direction": "long"},
                "manager": {}, "decision": {},
            }),
        ):
            snapshot, review = _build_market_agent_review("XBTUSD", "1h", 100, source="kraken_spot")
        self.assertEqual(snapshot["market_data_source"], "Kraken Spot")
        self.assertEqual(snapshot["market"], "Kraken Spot")
        self.assertEqual(snapshot["kraken_context"]["venue"], "kraken")
        self.assertEqual(snapshot["liquidity_status"], "available")
        self.assertEqual(review["market_data_source"], "Kraken Spot")
        self.assertEqual(review["trade_plan"]["status"], "sem_entrada")
        self.assertEqual(review["decision"]["order_execution"], "disabled")
        self.assertFalse(review["platform_policy"]["trade_proposal_allowed"])
        fetch_binance_book.assert_not_called()
        fetch_binance_candles.assert_not_called()


    def test_okx_spot_analysis_uses_explicit_closed_ohlc_without_binance_fallback(self):
        from datetime import timedelta
        now = datetime.now(timezone.utc)
        analyzed = {
            **market_snapshot(), "symbol": "BTC-USDT", "market": "OKX Spot",
            "observed_at": now.isoformat(),
            "last_candle_close_time": (now - timedelta(minutes=1)).isoformat(),
        }
        candles = [[int(now.timestamp() * 1000) - i * 3_600_000, "100", "101", "99", "100", "12", 0]
                   for i in range(60)]
        meta = {
            "venue": "okx", "market": "OKX Spot", "source": "OKX public history-candles endpoint",
            "volume_semantics": "source_reported_base_asset_trade_volume",
            "taker_buy_volume": "unavailable_from_public_OHLC",
            "limitations": ["OKX public OHLC limitations."], "execution": "disabled",
        }
        with (
            patch("central.server.fetch_okx_spot_ohlc", return_value=(candles, meta)) as fetch_okx,
            patch("central.server.fetch_klines") as fetch_binance,
            patch("central.server.analyze_klines", return_value=analyzed),
            patch("central.server._snapshot_freshness_reason", return_value=None),
        ):
            response = self.client.get(
                "/api/market/analysis?symbol=BTC-USDT&interval=1h&limit=60&source=okx_spot",
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertEqual(payload["market_data_source"], "OKX Spot")
        self.assertEqual(payload["market"], "OKX Spot")
        self.assertEqual(payload["source"], "OKX public Spot OHLC API")
        self.assertEqual(payload["okx_ohlc_context"]["venue"], "okx")
        self.assertIn("taker-buy volume", " ".join(payload["limitations"]))
        self.assertEqual(payload["volume_source_semantics"], "source_reported_volume")
        fetch_okx.assert_called_once_with("BTC-USDT", "1h", 60)
        fetch_binance.assert_not_called()

    def test_okx_spot_analysis_attaches_only_venue_specific_order_book(self):
        from datetime import timedelta
        now = datetime.now(timezone.utc)
        analyzed = {
            **market_snapshot(), "symbol": "BTC-USDT", "market": "OKX Spot",
            "observed_at": now.isoformat(),
            "last_candle_close_time": (now - timedelta(minutes=1)).isoformat(),
        }
        candles = [[int(now.timestamp() * 1000) - i * 3_600_000, "100", "101", "99", "100", "12", 0]
                   for i in range(60)]
        meta = {"venue": "okx", "market": "OKX Spot", "limitations": [], "execution": "disabled"}
        book = {
            "status": "available", "venue": "okx", "best_bid": 99.9, "best_ask": 100.1,
            "mid_price": 100.0, "spread_bps": 20.0,
            "bid_depth_quote_1pct": 1000.0, "ask_depth_quote_1pct": 900.0,
            "depth_imbalance_1pct": 100 / 1900, "observed_at": now.isoformat(),
        }
        context = {"status": "available", "venue": "okx", "order_book": book, "ticker_24h": None}
        with (
            patch("central.server.fetch_okx_spot_ohlc", return_value=(candles, meta)),
            patch("central.server.fetch_okx_spot_context", return_value=context) as fetch_context,
            patch("central.server.analyze_klines", return_value=analyzed),
            patch("central.server._snapshot_freshness_reason", return_value=None),
            patch("central.server.evaluate_radar_data_gates", return_value={"status": "approved", "reasons": []}),
        ):
            response = self.client.get(
                "/api/market/analysis?symbol=BTC-USDT&interval=1h&limit=60&source=okx_spot&include_liquidity=true",
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertEqual(payload["okx_context"]["venue"], "okx")
        self.assertIn(payload["liquidity_status"], {"available", "available_with_reference_gap"})
        self.assertEqual(payload["radar_gate"]["status"], "approved")
        fetch_context.assert_called_once_with("BTC-USDT")

    def test_okx_spot_multi_agent_review_keeps_venue_and_blocks_paper_trade(self):
        from datetime import timedelta
        now = datetime.now(timezone.utc)
        analyzed = {
            **market_snapshot(), "symbol": "BTC-USDT", "market": "OKX Spot",
            "observed_at": now.isoformat(),
            "last_candle_close_time": (now - timedelta(minutes=1)).isoformat(),
        }
        candles = [[int(now.timestamp() * 1000) - i * 3_600_000, "100", "101", "99", "100", "12", 0]
                   for i in range(60)]
        meta = {"venue": "okx", "market": "OKX Spot", "limitations": ["no taker-buy"]}
        book = {
            "status": "available", "venue": "okx", "best_bid": 99.9, "best_ask": 100.1,
            "mid_price": 100.0, "spread_bps": 20.0, "bid_depth_quote_1pct": 1000.0,
            "ask_depth_quote_1pct": 900.0, "depth_imbalance_1pct": 100 / 1900,
            "observed_at": now.isoformat(),
        }
        with (
            patch("central.server.runtime_status", return_value={"configured": True}),
            patch("central.server._load_market_candles", return_value=("BTC-USDT", "1h", 100, candles, "OKX Spot", meta)),
            patch("central.server.analyze_klines", return_value=analyzed),
            patch("central.server.fetch_okx_spot_context", return_value={"status": "available", "venue": "okx", "order_book": book}),
            patch("central.server.fetch_order_book") as fetch_binance_book,
            patch("central.server.fetch_klines") as fetch_binance_candles,
            patch("central.server.fetch_brazil_macro_snapshot", return_value={"indicators": {}, "limitations": []}),
            patch("central.server.fetch_global_central_bank_news", return_value={"items": [], "sources": [], "limitations": []}),
            patch("central.server.fetch_economic_calendar", return_value={"status": "available", "events": [], "sources": [], "limitations": []}),
            patch("central.server.generate_multi_agent_review", return_value={
                "trade_plan": {"status": "proposta", "direction": "long"},
                "manager": {}, "decision": {},
            }),
        ):
            snapshot, review = _build_market_agent_review("BTC-USDT", "1h", 100, source="okx_spot")
        self.assertEqual(snapshot["market_data_source"], "OKX Spot")
        self.assertEqual(snapshot["market"], "OKX Spot")
        self.assertEqual(snapshot["okx_context"]["venue"], "okx")
        self.assertEqual(snapshot["liquidity_status"], "available")
        self.assertEqual(review["market_data_source"], "OKX Spot")
        self.assertEqual(review["trade_plan"]["status"], "sem_entrada")
        self.assertEqual(review["decision"]["order_execution"], "disabled")
        self.assertFalse(review["platform_policy"]["trade_proposal_allowed"])
        fetch_binance_book.assert_not_called()
        fetch_binance_candles.assert_not_called()


if __name__ == "__main__":
    unittest.main()
