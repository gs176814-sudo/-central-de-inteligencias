import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from central.server import app

TOKEN = "browser-control-test-token-1234567890"


class BrowserControlApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "CENTRAL_API_TOKEN": TOKEN,
            "CENTRAL_DATABASE_PATH": str(Path(self.temp.name) / "browser.sqlite3"),
        }, clear=True)
        self.env.start()
        self.client = TestClient(app, base_url="https://central-de-inteligencias-2vea.onrender.com")
        self.headers = {"Authorization": "Bearer " + TOKEN}

    def tearDown(self):
        self.client.close()
        self.env.stop()
        self.temp.cleanup()

    def pair(self, origins=None):
        response = self.client.post("/api/browser/pairing/start", headers=self.headers, json={
            "device_label": "Chrome de teste",
            "allowed_origins": origins or ["https://example.test"],
        })
        self.assertEqual(response.status_code, 200, response.text)
        pairing = response.json()
        self.last_pairing_code = pairing["code"]
        paired = self.client.post("/api/browser/pair", json={
            "code": pairing["code"], "device_label": "Chrome de teste",
        })
        self.assertEqual(paired.status_code, 200, paired.text)
        return paired.json()

    def test_pairing_uses_one_time_code_and_returns_separate_device_credential(self):
        device = self.pair()
        self.assertEqual(len(device["device_token"]), 64)
        replay = self.client.post("/api/browser/pair", json={
            "code": self.last_pairing_code, "device_label": "Replay",
        })
        self.assertEqual(replay.status_code, 401)
        self.assertNotIn("device_token", self.client.get(
            "/api/browser/devices", headers=self.headers
        ).text)

    def test_command_is_durable_idempotent_and_claimed_by_paired_device(self):
        device = self.pair()
        body = {
            "device_id": device["device_id"], "action": "inspect",
            "origin": "https://example.test", "idempotency_key": "inspect-test-000001",
        }
        first = self.client.post("/api/browser/commands", headers=self.headers, json=body)
        self.assertEqual(first.status_code, 200, first.text)
        second = self.client.post("/api/browser/commands", headers=self.headers, json=body)
        self.assertEqual(second.status_code, 200, second.text)
        self.assertTrue(second.json()["duplicate"])
        token_headers = {"Authorization": "Bearer " + device["device_token"]}
        claimed = self.client.get("/api/browser/device/next", headers=token_headers)
        self.assertEqual(claimed.status_code, 200, claimed.text)
        self.assertEqual(claimed.json()["command"]["id"], first.json()["command"]["id"])
        self.assertEqual(claimed.json()["command"]["status"], "leased")

    def test_idempotency_key_cannot_be_reused_with_changed_payload(self):
        device = self.pair()
        body = {
            "device_id": device["device_id"], "action": "type",
            "origin": "https://example.test", "selector": "input[name=search]",
            "value": "alpha", "idempotency_key": "same-key-browser-000001",
        }
        first = self.client.post("/api/browser/commands", headers=self.headers, json=body)
        self.assertEqual(first.status_code, 200, first.text)
        same = self.client.post("/api/browser/commands", headers=self.headers, json=body)
        self.assertTrue(same.json()["duplicate"])
        changed = {**body, "value": "beta"}
        conflict = self.client.post("/api/browser/commands", headers=self.headers, json=changed)
        self.assertEqual(conflict.status_code, 409)

    def test_stale_lease_token_cannot_submit_after_reclaim(self):
        from datetime import datetime, timedelta, timezone
        from central.server import configured_store

        device = self.pair()
        created = self.client.post("/api/browser/commands", headers=self.headers, json={
            "device_id": device["device_id"], "action": "inspect",
            "origin": "https://example.test", "idempotency_key": "stale-lease-browser-0001",
        }).json()["command"]
        headers = {"Authorization": "Bearer " + device["device_token"]}
        first = self.client.get("/api/browser/device/next", headers=headers).json()["command"]
        store = configured_store()
        stored = {k: v for k, v in first.items() if k not in {"lease_token", "id", "created_at", "updated_at"}}
        stored["lease_expires_at"] = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
        store.update_record("tasks", created["id"], stored)
        second = self.client.get("/api/browser/device/next", headers=headers).json()["command"]
        self.assertNotEqual(first["lease_token"], second["lease_token"])
        stale = self.client.post("/api/browser/device/result", headers=headers, json={
            "command_id": created["id"], "lease_token": first["lease_token"],
            "status": "completed", "result": {"ok": True},
        })
        self.assertEqual(stale.status_code, 409)

    def test_device_executes_commands_in_fifo_order_one_at_a_time(self):
        device = self.pair()
        headers = {"Authorization": "Bearer " + device["device_token"]}
        ids = []
        for key in ("fifo-test-command-0001", "fifo-test-command-0002"):
            response = self.client.post("/api/browser/commands", headers=self.headers, json={
                "device_id": device["device_id"], "action": "inspect",
                "origin": "https://example.test", "idempotency_key": key,
            })
            self.assertEqual(response.status_code, 200, response.text)
            ids.append(response.json()["command"]["id"])
        first = self.client.get("/api/browser/device/next", headers=headers).json()["command"]
        self.assertEqual(first["id"], ids[0])
        blocked = self.client.get("/api/browser/device/next", headers=headers).json()
        self.assertIsNone(blocked["command"])
        receipt = self.client.post("/api/browser/device/result", headers=headers, json={
            "command_id": first["id"], "lease_token": first["lease_token"],
            "status": "completed", "result": {"ok": True, "title": "one"},
        })
        self.assertEqual(receipt.status_code, 200, receipt.text)
        second = self.client.get("/api/browser/device/next", headers=headers).json()["command"]
        self.assertEqual(second["id"], ids[1])

    def test_result_is_single_use_and_audited(self):
        device = self.pair()
        created = self.client.post("/api/browser/commands", headers=self.headers, json={
            "device_id": device["device_id"], "action": "inspect",
            "origin": "https://example.test", "idempotency_key": "inspect-test-000002",
        }).json()["command"]
        device_headers = {"Authorization": "Bearer " + device["device_token"]}
        claimed = self.client.get("/api/browser/device/next", headers=device_headers)
        self.assertEqual(claimed.status_code, 200, claimed.text)
        payload = {"command_id": created["id"], "lease_token": claimed.json()["command"]["lease_token"], "status": "completed",
                   "result": {"ok": True, "title": "Fixture", "text": "Página de teste"}}
        result = self.client.post("/api/browser/device/result", headers=device_headers, json=payload)
        self.assertEqual(result.status_code, 200, result.text)
        replay = self.client.post("/api/browser/device/result", headers=device_headers, json=payload)
        self.assertEqual(replay.status_code, 409)

    def test_revoked_device_cannot_poll(self):
        device = self.pair()
        response = self.client.post(
            f"/api/browser/devices/{device['device_id']}/revoke", headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        poll = self.client.get("/api/browser/device/next", headers={
            "Authorization": "Bearer " + device["device_token"]
        })
        self.assertEqual(poll.status_code, 401)

    def test_origin_allowlist_rejects_private_and_financial_destinations(self):
        for origin in ("https://127.0.0.1", "https://localhost", "https://binance.com"):
            with self.subTest(origin=origin):
                response = self.client.post("/api/browser/pairing/start", headers=self.headers, json={
                    "device_label": "Blocked", "allowed_origins": [origin],
                })
                self.assertEqual(response.status_code, 422)

    def test_command_cannot_escape_paired_origin_or_use_sensitive_action(self):
        device = self.pair()
        base = {
            "device_id": device["device_id"], "action": "navigate",
            "origin": "https://example.test", "url": "https://other.test/path",
            "idempotency_key": "navigate-test-000001",
        }
        response = self.client.post("/api/browser/commands", headers=self.headers, json=base)
        self.assertEqual(response.status_code, 403)
        sensitive = {**base, "action": "click", "url": "",
                     "selector": "button#submit-order", "idempotency_key": "sensitive-test-000001"}
        response = self.client.post("/api/browser/commands", headers=self.headers, json=sensitive)
        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()
