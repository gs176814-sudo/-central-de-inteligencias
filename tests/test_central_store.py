import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from central.server import CentralStore, RESOURCES, SnapshotConflictError, app, configured_store


class CentralStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = CentralStore(Path(self.temp.name) / "central.sqlite3")

    def tearDown(self):
        self.temp.cleanup()


    def test_postgres_url_selects_postgres_backend(self):
        store = CentralStore("postgresql://user:password@localhost/database")
        self.assertTrue(store.is_postgres)

    def test_configured_store_prefers_database_url(self):
        with patch.dict(os.environ, {
            "CENTRAL_DATABASE_URL": "postgresql://user:password@localhost/database",
            "CENTRAL_DATABASE_PATH": "/tmp/should-not-be-used.sqlite3",
        }):
            store = configured_store()
        self.assertTrue(store.is_postgres)
        self.assertTrue(store.database_path.startswith("postgresql://"))

    def test_persists_records_between_store_instances(self):
        created = self.store.create_record("tasks", {"title": "Auditar projeto"})
        reopened = CentralStore(self.store.database_path)
        items = reopened.list_records("tasks")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["id"], created["id"])
        self.assertEqual(items[0]["title"], "Auditar projeto")

    def test_in_memory_database_persists_between_connections(self):
        memory_store = CentralStore(":memory:")
        created = memory_store.create_record("tasks", {"title": "Memória compartilhada"})
        listed = memory_store.list_records("tasks")
        self.assertEqual(listed[0]["id"], created["id"])
        self.assertEqual(listed[0]["title"], "Memória compartilhada")

    def test_record_listing_supports_bounded_pagination(self):
        for title in ("A", "B", "C"):
            self.store.create_record("tasks", {"title": title})
        page = self.store.list_records("tasks", limit=2, offset=1)
        self.assertEqual(len(page), 2)

    def test_update_and_delete_are_scoped_to_resource(self):
        created = self.store.create_record("agents", {"name": "Analista"})
        self.assertIsNone(self.store.update_record("tasks", created["id"], {"name": "X"}))
        updated = self.store.update_record("agents", created["id"], {"name": "Analista macro"})
        self.assertEqual(updated["name"], "Analista macro")
        self.assertTrue(self.store.delete_record("agents", created["id"]))
        self.assertFalse(self.store.delete_record("agents", created["id"]))

    def test_audit_log_records_mutations(self):
        item = self.store.create_record("memory", {"title": "Decisão"})
        self.store.update_record("memory", item["id"], {"title": "Decisão revista"})
        self.store.delete_record("memory", item["id"])
        self.assertEqual([event["event"] for event in self.store.audit_events()],
                         ["created", "updated", "deleted"])

    def test_crud_mutations_increment_snapshot_revision(self):
        self.assertEqual(self.store.get_snapshot_state()["revision"], 0)
        item = self.store.create_record("tasks", {"title": "Criada"})
        self.assertEqual(self.store.get_snapshot_state()["revision"], 1)
        self.store.update_record("tasks", item["id"], {"title": "Atualizada"})
        self.assertEqual(self.store.get_snapshot_state()["revision"], 2)
        self.store.delete_record("tasks", item["id"])
        self.assertEqual(self.store.get_snapshot_state()["revision"], 3)

    def test_stale_snapshot_cannot_overwrite_crud_mutations(self):
        item = self.store.create_record("tasks", {"title": "Registro mais recente"})
        empty = {"agents": [], "tasks": [], "projects": [], "approvals": [], "memory": []}
        with self.assertRaises(SnapshotConflictError):
            self.store.replace_snapshot(empty, expected_revision=0)
        current = self.store.get_snapshot_state()
        self.assertEqual(current["revision"], 1)
        self.assertEqual(current["data"]["tasks"][0]["id"], item["id"])

    def test_rejects_unknown_resource(self):
        with self.assertRaises(ValueError):
            self.store.list_records("secrets")

    def test_server_generated_id_cannot_be_overridden_by_record_data(self):
        created = self.store.create_record("tasks", {"id": "forged", "title": "Teste"})
        self.assertNotEqual(created["id"], "forged")
        listed = self.store.list_records("tasks")
        self.assertEqual(listed[0]["id"], created["id"])

    def test_allowed_resources_are_explicit(self):
        self.assertEqual(RESOURCES, {"agents", "tasks", "projects", "approvals", "memory"})



    def test_snapshot_round_trip_preserves_records_and_audits_replacement(self):
        original = {
            "agents": [{"id": "agent-1", "name": "Analista", "created_at": "2026-01-01T00:00:00Z"}],
            "tasks": [{"id": "task-1", "title": "Tarefa", "created_at": "2026-01-02T00:00:00Z"}],
            "projects": [], "approvals": [], "memory": [],
        }
        result = self.store.replace_snapshot(original, expected_revision=0)
        self.assertEqual(result["counts"]["agents"], 1)
        self.assertEqual(result["revision"], 1)
        restored = self.store.get_snapshot()
        self.assertEqual(restored["agents"][0]["id"], "agent-1")
        self.assertEqual(restored["tasks"][0]["title"], "Tarefa")
        self.assertEqual(self.store.audit_events()[-1]["event"], "snapshot_replaced")

    def test_stale_snapshot_revision_cannot_overwrite_newer_data(self):
        empty = {"agents": [], "tasks": [], "projects": [], "approvals": [], "memory": []}
        current = {**empty, "tasks": [{"id": "new", "title": "Versão atual"}]}
        stale = {**empty, "tasks": [{"id": "old", "title": "Versão antiga"}]}
        self.store.replace_snapshot(current, expected_revision=0)
        with self.assertRaises(SnapshotConflictError):
            self.store.replace_snapshot(stale, expected_revision=0)
        state = self.store.get_snapshot_state()
        self.assertEqual(state["revision"], 1)
        self.assertEqual(state["data"]["tasks"][0]["title"], "Versão atual")

    def test_snapshot_rejects_duplicate_ids_without_replacing_existing_data(self):
        self.store.create_record("tasks", {"title": "Preservar"})
        invalid = {"agents": [{"id": "same"}], "tasks": [{"id": "same"}],
                   "projects": [], "approvals": [], "memory": []}
        with self.assertRaises(ValueError):
            self.store.replace_snapshot(invalid, expected_revision=0)
        self.assertEqual(self.store.list_records("tasks")[0]["title"], "Preservar")


    def test_audit_events_support_newest_first_pagination_without_changing_default(self):
        self.store.create_record("memory", {"title": "primeiro"})
        self.store.create_record("memory", {"title": "segundo"})
        chronological = self.store.audit_events(limit=10)
        newest = self.store.audit_events(limit=1, newest_first=True)
        self.assertEqual(chronological[0]["event"], "created")
        self.assertEqual(newest[0]["record_id"], chronological[-1]["record_id"])
        self.assertEqual(len(self.store.audit_events(limit=1, offset=1, newest_first=True)), 1)

    def test_paper_trade_lifecycle_is_recorded_in_audit_log(self):
        trade = {
            "kind": "paper_trade", "symbol": "BTCUSDT", "side": "long",
            "entry_price": 100.0, "quantity": 0.25, "source": "Binance Spot",
            "status": "open", "exit_price": None, "exit_reason": None, "net_pnl": None,
            "thesis": "Texto livre que não deve ir para o log de auditoria.",
        }
        created = self.store.create_paper_trade(trade)
        closed = {
            **trade, "status": "closed", "exit_price": 105.0,
            "exit_reason": "manual", "net_pnl": 1.0,
        }
        updated = self.store.update_paper_trade_if_unchanged(created["id"], created, closed)
        self.assertEqual(updated["status"], "closed")
        events = [
            item for item in self.store.audit_events()
            if item["resource"] == "paper_trades" and item["record_id"] == created["id"]
        ]
        self.assertEqual([item["event"] for item in events], [
            "paper_trade_created", "paper_trade_closed",
        ])
        details = json.loads(events[-1]["details"])
        self.assertEqual(details["status_before"], "open")
        self.assertEqual(details["status_after"], "closed")
        self.assertEqual(details["net_pnl"], 1.0)
        self.assertNotIn("Texto livre", events[-1]["details"])

    def test_trade_proposals_persist_and_accept_only_one_terminal_decision(self):
        proposal = self.store.create_trade_proposal({
            "kind": "trade_proposal", "symbol": "BTCUSDT", "interval": "1h",
            "status": "pending", "payload_hash": "immutable-hash",
            "trade_plan": {"direction": "long", "entry": 100.0},
            "expires_at": "2099-01-01T00:00:00+00:00",
        })
        reopened = CentralStore(self.store.database_path)
        loaded = reopened.get_trade_proposal(proposal["id"])
        self.assertEqual(loaded["status"], "pending")
        self.assertEqual(loaded["payload_hash"], "immutable-hash")
        decided = reopened.decide_trade_proposal(proposal["id"], {
            "status": "approved_pending_simulation_sizing",
            "decided_by": "CEO", "decision_reason": "Aprovada após revalidação.",
        })
        self.assertEqual(decided["status"], "approved_pending_simulation_sizing")
        self.assertIsNone(reopened.decide_trade_proposal(proposal["id"], {
            "status": "rejected", "decided_by": "CEO",
        }))
        self.assertEqual(reopened.list_trade_proposals()[0]["id"], proposal["id"])
        events = [x["event"] for x in reopened.audit_events()]
        self.assertEqual(events, ["trade_proposal_created", "trade_proposal_approved_pending_simulation_sizing"])

    def test_trade_proposals_reject_invalid_records_and_terminal_states(self):
        with self.assertRaises(ValueError):
            self.store.create_trade_proposal({"kind": "paper_trade", "status": "pending"})
        with self.assertRaises(ValueError):
            self.store.create_trade_proposal({"kind": "trade_proposal", "status": "approved"})
        with self.assertRaises(ValueError):
            self.store.decide_trade_proposal("missing", {"status": "pending"})

    def test_market_forecast_journal_persists_and_updates_without_touching_snapshot(self):
        data = {
            "kind": "market_forecast", "symbol": "BTCUSDT", "interval": "1h",
            "decision_status": "sem_entrada", "evaluation_status": "pending",
            "evaluation": {"1h": {"status": "pending"}},
        }
        before_revision = self.store.get_snapshot_state()["revision"]
        created = self.store.create_market_forecast(data)
        reopened = CentralStore(self.store.database_path)
        items = reopened.list_market_forecasts()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["id"], created["id"])
        self.assertEqual(items[0]["decision_status"], "sem_entrada")
        updated_data = {**data, "evaluation_status": "partial",
                        "evaluation": {"1h": {"status": "evaluated", "return_pct": 0.5}}}
        updated = reopened.update_market_forecast(created["id"], updated_data)
        self.assertEqual(updated["evaluation_status"], "partial")
        self.assertEqual(self.store.get_snapshot_state()["revision"], before_revision)
        self.assertEqual([x["event"] for x in self.store.audit_events()],
                         ["market_forecast_created", "market_forecast_updated"])

    def test_market_forecast_history_supports_offset_pagination_and_total_count(self):
        for index in range(3):
            self.store.create_market_forecast({
                "kind": "market_forecast", "symbol": f"BTCUSDT{index}", "interval": "1h",
                "decision_status": "sem_entrada", "evaluation_status": "pending", "evaluation": {},
            })
        first_page = self.store.list_market_forecasts(limit=2, offset=0)
        second_page = self.store.list_market_forecasts(limit=2, offset=2)
        self.assertEqual(self.store.count_market_forecasts(), 3)
        self.assertEqual(len(first_page), 2)
        self.assertEqual(len(second_page), 1)
        self.assertEqual(
            {item["id"] for item in first_page}.isdisjoint({item["id"] for item in second_page}),
            True,
        )
        with self.assertRaises(ValueError):
            self.store.list_market_forecasts(limit=1001, offset=0)
        with self.assertRaises(ValueError):
            self.store.list_market_forecasts(limit=10, offset=-1)

    def test_market_forecast_history_can_be_ordered_oldest_first(self):
        import time
        oldest = self.store.create_market_forecast({
            "kind": "market_forecast", "symbol": "BTCUSDT", "interval": "1h",
            "decision_status": "sem_entrada", "evaluation_status": "pending", "evaluation": {},
        })
        time.sleep(0.002)
        newest = self.store.create_market_forecast({
            "kind": "market_forecast", "symbol": "ETHUSDT", "interval": "1h",
            "decision_status": "sem_entrada", "evaluation_status": "pending", "evaluation": {},
        })
        ordered = self.store.list_market_forecasts(limit=2, oldest_first=True)
        self.assertEqual([item["id"] for item in ordered], [oldest["id"], newest["id"]])

    def test_runtime_state_persists_between_store_instances(self):
        key = "market_forecast_evaluation_v1"
        self.store.set_runtime_state(key, {"offset": 500, "scan_total": 501})
        reopened = CentralStore(self.store.database_path)
        self.assertEqual(
            reopened.get_runtime_state(key),
            {"offset": 500, "scan_total": 501},
        )
        reopened.set_runtime_state(key, {"offset": 0, "scan_total": 501})
        self.assertEqual(self.store.get_runtime_state(key)["offset"], 0)

    def test_market_forecast_update_is_guarded_by_expected_snapshot(self):
        created = self.store.create_market_forecast({
            "kind": "market_forecast",
            "symbol": "BTCUSDT",
            "interval": "1h",
            "evaluation_status": "pending",
            "decision_status": "sem_entrada",
            "evaluation": {"1h": {"status": "pending"}},
        })
        listed = self.store.list_market_forecasts(limit=1)[0]
        updated_data = {
            key: value for key, value in listed.items()
            if key not in {"id", "created_at", "updated_at"}
        }
        updated_data["evaluation_status"] = "completed"
        updated = self.store.update_market_forecast(
            created["id"], updated_data, expected_data=listed
        )
        self.assertIsNotNone(updated)
        stale_update = self.store.update_market_forecast(
            created["id"], updated_data, expected_data=listed
        )
        self.assertIsNone(stale_update)

    def test_market_forecast_rejects_invalid_kind_and_non_finite_json(self):
        with self.assertRaises(ValueError):
            self.store.create_market_forecast({"kind": "paper_trade"})
        with self.assertRaises(ValueError):
            self.store.create_market_forecast({
                "kind": "market_forecast", "reference_price": float("nan")
            })


class CentralApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "CENTRAL_API_TOKEN": "test-token-that-is-long-enough-123456",
            "CENTRAL_DATABASE_PATH": str(Path(self.temp.name) / "api.sqlite3"),
            "CENTRAL_ALLOWED_ORIGINS": "https://example.test",
        })
        self.env.start()
        self.client = TestClient(app, base_url="https://example.test")

    def tearDown(self):
        self.client.close()
        self.env.stop()
        self.temp.cleanup()


    def test_manager_chat_routes_live_market_requests_to_market_engine(self):
        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        snapshot = {
            "symbol": "BTCUSDT", "market_data_source": "Binance Spot",
            "interval": "1h", "price": 90000.0, "bias": "neutro",
            "indicators": {}, "technical_evidence": {"sample_size": 100},
            "volume_evidence": {"status": "available"}, "liquidity": {},
            "chart_candles": [], "limitations": [],
        }
        review = {"manager_report": "Sem vantagem estatística demonstrada.",
                  "trade_plan": {"status": "sem_entrada", "reason": "Aguardar confirmação."}}
        with (
            patch("central.server._build_market_agent_review", return_value=(snapshot, review)) as market_call,
            patch("central.server.call_compatible") as provider_call,
        ):
            response = self.client.post(
                "/api/chat",
                json={
                    "conversation_id": "market-chat-123456",
                    "message": "Faça uma análise do BTC/USDT e me traga entrada e stop.",
                },
                headers=headers,
            )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["route"], "market_analysis")
        self.assertIn("ANÁLISE AUTOMÁTICA — BTC/USDT", payload["message"]["content"])
        market_call.assert_called_once()
        provider_call.assert_not_called()

    def test_manager_chat_does_not_route_general_education_as_live_market_request(self):
        from central.server import _is_live_market_request
        self.assertFalse(_is_live_market_request("Explique o que é stop loss e como funciona."))
        self.assertTrue(_is_live_market_request("Procurar oportunidades em vários ativos."))
        self.assertTrue(_is_live_market_request("Analisar ETHUSDT agora e definir entrada."))

    def test_market_proposal_requires_ceo_decision_and_live_price_revalidation(self):
        now = datetime.now(timezone.utc)
        observed = now.isoformat()
        candle_close = (now - timedelta(seconds=10)).isoformat()
        snapshot = {
            "symbol": "BTCUSDT", "interval": "1h",
            "source": "Binance public market-data API",
            "observed_at": observed, "last_candle_close_time": candle_close,
        }
        plan = {
            "status": "proposta", "direction": "long", "entry": 100.0,
            "stop_loss": 99.0, "take_profit": 102.0, "risk_reward": 2.0,
            "reference_price": 100.0, "reason": "Tese de teste",
            "invalidation": "Perda do suporte",
        }
        review = {
            "trade_plan": plan, "manager_report": "Relatório de teste",
            "market_data_source": "Binance Spot", "groups": [],
            "roles": [], "decision": {"order_execution": "disabled"},
        }
        forecast = {
            "kind": "market_forecast", "symbol": "BTCUSDT", "interval": "1h",
            "decision_status": "proposta", "evaluation_status": "pending",
            "evaluation": {},
        }
        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        with patch("central.server._build_market_agent_review", return_value=(snapshot, review)), \
             patch("central.server.build_market_forecast", return_value=forecast):
            created = self.client.post("/api/market/agents?symbol=BTCUSDT&interval=1h&limit=100", headers=headers)
        self.assertEqual(created.status_code, 200)
        proposal_id = created.json()["proposal_record"]["id"]
        self.assertEqual(created.json()["proposal_record"]["status"], "pending")

        current_snapshot = {
            **snapshot, "price": 100.1, "market_data_source": "Binance Spot",
        }
        with patch("central.server._load_market_candles", return_value=(
            "BTCUSDT", "1h", 100, [], "Binance Spot", None
        )), patch("central.server.analyze_klines", return_value=current_snapshot), \
             patch("central.server._snapshot_freshness_reason", return_value=None), \
             patch("central.server.fetch_order_book", return_value={"bids": [], "asks": []}), \
             patch("central.server.analyze_order_book", return_value={
                 "mid_price": 100.1, "observed_at": datetime.now(timezone.utc).isoformat()
             }):
            approved = self.client.post(
                f"/api/market/proposals/{proposal_id}/decision",
                json={"approve": True}, headers=headers,
            )
        self.assertEqual(approved.status_code, 200)
        self.assertEqual(approved.json()["status"], "approved_pending_simulation_sizing")
        self.assertEqual(approved.json()["dashboard"]["entry"], 100.0)
        self.assertEqual(approved.json()["execution"], "disabled")
        repeated = self.client.post(
            f"/api/market/proposals/{proposal_id}/decision",
            json={"approve": False}, headers=headers,
        )
        self.assertEqual(repeated.status_code, 409)

    def test_private_api_responses_are_not_cacheable_and_have_security_headers(self):
        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        response = self.client.get("/api/session/status", headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertIn("no-store", response.headers.get("cache-control", ""))
        self.assertIn("Authorization", response.headers.get("vary", ""))
        self.assertEqual(response.headers.get("x-content-type-options"), "nosniff")
        self.assertEqual(response.headers.get("x-frame-options"), "DENY")
        self.assertEqual(response.headers.get("referrer-policy"), "strict-origin-when-cross-origin")
        self.assertIn("camera=()", response.headers.get("permissions-policy", ""))
        self.assertTrue(response.headers.get("strict-transport-security", "").startswith("max-age=31536000"))

    def test_health_does_not_require_authentication(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["execution"], "disabled")
        self.assertEqual(response.json()["database"], "not_checked")

    def test_health_probe_does_not_wait_for_or_query_the_database(self):
        with patch("central.server.configured_store", side_effect=AssertionError("database must not be queried")):
            response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_health_requires_server_authentication_secret(self):
        with patch.dict(os.environ, {"CENTRAL_API_TOKEN": ""}):
            response = self.client.get("/health")
        self.assertEqual(response.status_code, 503)

    def test_authenticated_system_diagnostics_pings_database(self):
        class HealthyStore:
            def check_connection(self):
                return None

        self.assertEqual(self.client.get("/api/system/diagnostics").status_code, 401)
        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        with patch("central.server.configured_store", return_value=HealthyStore()):
            response = self.client.get("/api/system/diagnostics", headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["database"], "connected")
        self.assertEqual(response.json()["execution"], "disabled")

    def test_system_diagnostics_reports_database_failure_without_leaking_details(self):
        class FailedStore:
            def check_connection(self):
                raise RuntimeError("private connection string")

        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        with patch("central.server.configured_store", return_value=FailedStore()):
            response = self.client.get("/api/system/diagnostics", headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "degraded")
        self.assertEqual(response.json()["database"], "error")
        self.assertNotIn("private connection string", response.text)

    def test_data_routes_reject_missing_or_invalid_token(self):
        self.assertEqual(self.client.get("/api/tasks").status_code, 401)
        response = self.client.get("/api/tasks", headers={"Authorization": "Bearer wrong"})
        self.assertEqual(response.status_code, 401)

    def test_oversized_request_body_is_rejected(self):
        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        response = self.client.post(
            "/api/tasks",
            content='{"data":{"value":"' + ("x" * 270_000) + '"}}',
            headers={**headers, "Content-Type": "application/json"},
        )
        self.assertEqual(response.status_code, 413)

    def test_api_pagination_and_limit_validation(self):
        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        for title in ("A", "B", "C"):
            self.client.post("/api/tasks", json={"data": {"title": title}}, headers=headers)
        page = self.client.get("/api/tasks?limit=2&offset=1", headers=headers)
        self.assertEqual(page.status_code, 200)
        self.assertEqual(len(page.json()["items"]), 2)
        invalid = self.client.get("/api/tasks?limit=501", headers=headers)
        self.assertEqual(invalid.status_code, 422)
        audit = self.client.get("/api/audit/events?limit=2", headers=headers)
        self.assertEqual(len(audit.json()["items"]), 2)


    def test_snapshot_requires_authentication_and_round_trips(self):
        self.assertEqual(self.client.get("/api/snapshot").status_code, 401)
        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        payload = {"revision": 0, "data": {"agents": [], "tasks": [{"id": "t1", "title": "Persistir"}],
                            "projects": [], "approvals": [], "memory": []}}
        saved = self.client.put("/api/snapshot", json=payload, headers=headers)
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.json()["revision"], 1)
        loaded = self.client.get("/api/snapshot", headers=headers)
        self.assertEqual(loaded.json()["revision"], 1)
        self.assertEqual(loaded.json()["data"]["tasks"][0]["title"], "Persistir")
        stale = self.client.put("/api/snapshot", json=payload, headers=headers)
        self.assertEqual(stale.status_code, 409)
        unchanged = self.client.get("/api/snapshot", headers=headers)
        self.assertEqual(unchanged.json()["data"]["tasks"][0]["title"], "Persistir")

    def test_snapshot_rejects_duplicate_ids(self):
        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        payload = {"revision": 0, "data": {"agents": [{"id": "dup"}], "tasks": [{"id": "dup"}],
                            "projects": [], "approvals": [], "memory": []}}
        self.assertEqual(self.client.put("/api/snapshot", json=payload, headers=headers).status_code, 422)

    def test_web_interface_is_served_from_api_origin(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Central de Inteligências", response.text)

    def test_authenticated_crud_and_audit(self):
        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        created = self.client.post("/api/tasks", json={"data": {"title": "Teste"}},
                                   headers=headers)
        self.assertEqual(created.status_code, 201)
        record_id = created.json()["id"]
        listed = self.client.get("/api/tasks", headers=headers)
        self.assertEqual(listed.json()["items"][0]["title"], "Teste")
        updated = self.client.put(f"/api/tasks/{record_id}",
                                  json={"data": {"title": "Atualizada"}}, headers=headers)
        self.assertEqual(updated.status_code, 200)
        audit = self.client.get("/api/audit/events", headers=headers)
        self.assertEqual([x["event"] for x in audit.json()["items"]],
                         ["updated", "created"])
        deleted = self.client.delete(f"/api/tasks/{record_id}", headers=headers)
        self.assertEqual(deleted.status_code, 204)


    def test_login_creates_secure_cookie_and_restores_authenticated_session(self):
        token = "test-token-that-is-long-enough-123456"
        login = self.client.post(
            "/api/session/login",
            headers={"Authorization": "Bearer " + token},
        )
        self.assertEqual(login.status_code, 200)
        cookie_header = login.headers.get("set-cookie", "")
        self.assertIn("central_session=", cookie_header)
        self.assertIn("httponly", cookie_header.lower())
        self.assertIn("secure", cookie_header.lower())
        self.assertIn("samesite=strict", cookie_header.lower())

        status_response = self.client.get("/api/session/status")
        self.assertEqual(status_response.status_code, 200)
        self.assertTrue(status_response.json()["authenticated"])

        snapshot = self.client.get("/api/snapshot")
        self.assertEqual(snapshot.status_code, 200)
        self.assertEqual(snapshot.json()["revision"], 0)

        paper = self.client.get("/api/paper/trades")
        self.assertEqual(paper.status_code, 200)
        self.assertEqual(paper.json()["items"], [])

    def test_login_rejects_invalid_token_without_session_cookie(self):
        response = self.client.post(
            "/api/session/login",
            headers={"Authorization": "Bearer wrong-token"},
        )
        self.assertEqual(response.status_code, 401)
        self.assertNotIn("central_session=", response.headers.get("set-cookie", ""))

    def test_mt5_snapshots_upsert_latest_and_audit_without_unbounded_history(self):
        store = CentralStore(Path(self.temp.name) / "mt5-snapshots.sqlite3")
        data = {
            "schema_version": 1, "source": "MetaTrader5", "symbol": "EURUSD",
            "timeframe": "1h", "collected_at": "2026-12-28T18:00:00+00:00",
            "tick": {"bid": 1.1, "ask": 1.1002},
            "rates": [{"time": 1000, "close": 1.1}],
        }
        first = store.save_mt5_snapshot(data)
        second_data = {**data, "collected_at": "2026-12-28T18:01:00+00:00"}
        second = store.save_mt5_snapshot(second_data)
        self.assertEqual(first["created_at"], second["created_at"])
        self.assertNotEqual(first["updated_at"], second["updated_at"])
        latest = store.get_mt5_snapshot("EURUSD", "1h")
        self.assertEqual(latest["collected_at"], second_data["collected_at"])
        summaries = store.list_mt5_snapshots()
        self.assertEqual(len(summaries), 1)
        self.assertEqual(summaries[0]["bar_count"], 1)
        self.assertNotIn("rates", summaries[0])
        self.assertEqual(
            [event["event"] for event in store.audit_events()],
            ["mt5_market_snapshot_received"],
        )

    def test_mt5_snapshot_rejects_out_of_order_older_data(self):
        store = CentralStore(Path(self.temp.name) / "mt5-snapshots-stale.sqlite3")
        first = {
            "source": "MetaTrader5", "symbol": "EURUSD", "timeframe": "1h",
            "collected_at": "2026-12-28T18:10:00+00:00",
            "tick": {}, "rates": [],
        }
        store.save_mt5_snapshot(first)
        older = {**first, "collected_at": "2026-12-28T18:09:00+00:00"}
        with self.assertRaisesRegex(ValueError, "atrasado"):
            store.save_mt5_snapshot(older)

    def test_manual_market_snapshots_upsert_per_venue_and_audit(self):
        store = CentralStore(Path(self.temp.name) / "manual-market.sqlite3")
        data = {
            "source": "Manual CSV: Quotex", "venue": "Quotex",
            "symbol": "EURUSD_OTC", "timeframe": "1h",
            "collected_at": "2026-12-28T18:00:00+00:00",
            "rates": [{"time": 1000, "close": 1.1}],
        }
        first = store.save_manual_market_snapshot(data)
        second = store.save_manual_market_snapshot({
            **data, "collected_at": "2026-12-28T18:01:00+00:00",
            "rates": [{"time": 2000, "close": 1.1}],
        })
        self.assertEqual(first["created_at"], second["created_at"])
        latest = store.get_manual_market_snapshot("Quotex", "EURUSD_OTC", "1h")
        self.assertEqual(latest["collected_at"], "2026-12-28T18:01:00+00:00")
        self.assertEqual([rate["time"] for rate in latest["rates"]], [1000, 2000])
        summaries = store.list_manual_market_snapshots("EURUSD_OTC", "1h")
        self.assertEqual(len(summaries), 1)
        self.assertEqual(summaries[0]["venue"], "Quotex")
        self.assertNotIn("rates", summaries[0])
        self.assertEqual(
            [event["event"] for event in store.audit_events()],
            ["manual_market_snapshot_received"],
        )

    def test_manual_market_snapshot_rejects_out_of_order_import(self):
        store = CentralStore(Path(self.temp.name) / "manual-market-stale.sqlite3")
        data = {
            "source": "Manual CSV: IQ Option", "venue": "IQ Option",
            "symbol": "EURUSD-OTC", "timeframe": "1h",
            "collected_at": "2026-12-28T18:10:00+00:00", "rates": [],
        }
        store.save_manual_market_snapshot(data)
        with self.assertRaisesRegex(ValueError, "atrasada"):
            store.save_manual_market_snapshot({
                **data, "collected_at": "2026-12-28T18:09:00+00:00",
                "rates": [{"time": 900}],
            })

    def test_manual_market_snapshot_rejects_older_candles_even_if_uploaded_later(self):
        store = CentralStore(Path(self.temp.name) / "manual-market-candle-order.sqlite3")
        data = {
            "source": "Manual CSV: Quotex", "venue": "Quotex",
            "symbol": "EURUSD_OTC", "timeframe": "1h",
            "collected_at": "2026-12-28T18:10:00+00:00",
            "rates": [{"time": 2000, "close": 1.1}],
        }
        store.save_manual_market_snapshot(data)
        with self.assertRaisesRegex(ValueError, "atrasada"):
            store.save_manual_market_snapshot({
                **data, "collected_at": "2026-12-28T18:11:00+00:00",
                "rates": [{"time": 1900, "close": 1.09}],
            })

    def test_paper_trade_api_requires_evidence_and_risk_then_persists_close(self):
        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        incomplete = self.client.post(
            "/api/paper/trades",
            json={"symbol": "BTCUSDT", "entry_price": 100, "quantity": 1},
            headers=headers,
        )
        self.assertEqual(incomplete.status_code, 422)

        payload = {
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 10, "slippage_bps": 5,
            "source": "Binance Spot", "observed_at": "2026-12-27T12:00:00Z",
            "interval": "1h",
            "thesis": "Tendência, volume e estrutura sustentam a hipótese.",
            "invalidation": "Fechamento abaixo do suporte definido.",
            "stop_price": 95, "target_price": 110,
        }
        opened = self.client.post("/api/paper/trades", json=payload, headers=headers)
        self.assertEqual(opened.status_code, 201)
        trade = opened.json()
        self.assertEqual(trade["source"], "Binance Spot")
        self.assertGreater(trade["risk_amount"], 0)

        with patch("central.server.fetch_order_book", side_effect=ValueError("book unavailable")):
            closed = self.client.post(
                f"/api/paper/trades/{trade['id']}/close",
                json={
                    "exit_price": 105, "exit_source": "Binance Spot",
                    "exit_observed_at": "2026-12-27T13:00:00Z",
                },
                headers=headers,
            )
        self.assertEqual(closed.status_code, 200)
        self.assertEqual(closed.json()["status"], "closed")
        self.assertIsNotNone(closed.json()["r_multiple"])

    def test_manual_close_returns_conflict_if_trade_changed_concurrently(self):
        from central.server import configured_store
        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        payload = {
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 10, "slippage_bps": 5,
            "source": "Binance Spot", "observed_at": "2026-12-27T12:00:00Z",
            "interval": "1h",
            "thesis": "Tendência, volume e estrutura sustentam a hipótese.",
            "invalidation": "Fechamento abaixo do suporte definido.",
            "stop_price": 95, "target_price": 110,
        }
        opened = self.client.post("/api/paper/trades", json=payload, headers=headers)
        self.assertEqual(opened.status_code, 201)
        store = configured_store()
        with patch("central.server.configured_store", return_value=store):
            with patch.object(store, "update_paper_trade_if_unchanged", return_value=None):
                with patch("central.server.fetch_order_book", side_effect=ValueError("book unavailable")):
                    response = self.client.post(
                        f"/api/paper/trades/{opened.json()['id']}/close",
                        json={
                            "exit_price": 105, "exit_source": "Binance Spot",
                            "exit_observed_at": "2026-12-27T13:00:00Z",
                        },
                        headers=headers,
                    )
        self.assertEqual(response.status_code, 409)
        self.assertIn("alterada por outra solicitação", response.json()["detail"])

    def test_authenticated_monitor_closes_virtual_trade_when_closed_candle_hits_target(self):
        headers = {"Authorization": "Bearer test-token-that-is-long-enough-123456"}
        now = datetime.now(timezone.utc)
        payload = {
            "symbol": "BTCUSDT", "entry_price": 100, "quantity": 1,
            "fee_bps": 10, "slippage_bps": 5,
            "source": "Binance Spot", "observed_at": (now.replace(microsecond=0)).isoformat(),
            "interval": "1h",
            "thesis": "Tendência, volume e estrutura sustentam a hipótese.",
            "invalidation": "Fechamento abaixo do suporte definido.",
            "stop_price": 95, "target_price": 110,
        }
        opened = self.client.post("/api/paper/trades", json=payload, headers=headers)
        self.assertEqual(opened.status_code, 201)
        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        first_open = now_ms - 60 * 3_600_000
        candles = [
            [first_open + i * 3_600_000, "100", "104", "99", "101", "10",
             first_open + (i + 1) * 3_600_000 - 1]
            for i in range(59)
        ]
        final_open = now_ms + 10_000
        candles.append([final_open, "100", "112", "99", "111", "10",
                        final_open + 3_599_999])
        with patch("central.server.fetch_klines", return_value=candles):
            monitored = self.client.post("/api/paper/trades/monitor", headers=headers)
        self.assertEqual(monitored.status_code, 200)
        self.assertEqual(monitored.json()["closed"], 1)
        self.assertEqual(monitored.json()["results"][0]["reason"], "take_profit")
        stored = self.client.get("/api/paper/trades", headers=headers).json()["items"][0]
        self.assertEqual(stored["status"], "closed")
        self.assertEqual(stored["exit_reason"], "take_profit")

    def test_monitor_requires_ceo_authentication(self):
        response = self.client.post("/api/paper/trades/monitor")
        self.assertEqual(response.status_code, 401)


if __name__ == "__main__":
    unittest.main()
