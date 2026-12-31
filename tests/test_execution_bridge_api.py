import os
import secrets
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from central.server import app, CentralStore


class LocalExecutionBridgeApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database = str(Path(self.temp.name) / "central.sqlite3")
        self.token = "ceo-test-token-" + secrets.token_hex(24)
        self.env = patch.dict(os.environ, {
            "CENTRAL_API_TOKEN": self.token,
            "CENTRAL_DATABASE_PATH": self.database,
        }, clear=True)
        self.env.start()
        self.client = TestClient(app)
        self.headers = {"Authorization": "Bearer " + self.token}

    def tearDown(self):
        self.client.close()
        self.env.stop()
        self.temp.cleanup()

    def pair_device(self):
        started = self.client.post("/api/execution-bridge/pairing/start", headers=self.headers)
        self.assertEqual(started.status_code, 200)
        code = started.json()["pairing_code"]
        paired = self.client.post(
            "/api/execution-bridge/pairing/complete",
            json={"pairing_code": code, "device_label": "PC de teste"},
        )
        self.assertEqual(paired.status_code, 200)
        return paired.json()

    def test_ceo_pairs_device_and_pairing_code_is_single_use(self):
        started = self.client.post("/api/execution-bridge/pairing/start", headers=self.headers)
        self.assertEqual(started.status_code, 200)
        code = started.json()["pairing_code"]
        paired = self.client.post(
            "/api/execution-bridge/pairing/complete",
            json={"pairing_code": code, "device_label": "PC CEO"},
        )
        self.assertEqual(paired.status_code, 200)
        self.assertGreaterEqual(len(paired.json()["device_token"]), 32)
        replay = self.client.post(
            "/api/execution-bridge/pairing/complete",
            json={"pairing_code": code, "device_label": "Segundo PC"},
        )
        self.assertEqual(replay.status_code, 400)
        devices = self.client.get("/api/execution-bridge/devices", headers=self.headers)
        self.assertEqual(len(devices.json()["items"]), 1)
        self.assertNotIn(paired.json()["device_token"], devices.text)

    def test_device_polls_and_acknowledges_ping_only(self):
        paired = self.pair_device()
        device_headers = {"Authorization": "Bearer " + paired["device_token"]}
        queued = self.client.post(
            "/api/execution-bridge/devices/" + paired["device_id"] + "/ping",
            headers=self.headers,
        )
        self.assertEqual(queued.status_code, 200)
        command = self.client.get("/api/execution-bridge/commands/poll", headers=device_headers)
        self.assertEqual(command.status_code, 200)
        self.assertEqual(command.json()["command"]["command"], "ping")
        finished = self.client.post(
            "/api/execution-bridge/commands/" + command.json()["command"]["id"] + "/result",
            json={"status": "succeeded", "message": "Ponte ativa."},
            headers=device_headers,
        )
        self.assertEqual(finished.status_code, 200)
        history = self.client.get(
            "/api/execution-bridge/devices/" + paired["device_id"] + "/commands",
            headers=self.headers,
        )
        self.assertEqual(history.json()["items"][0]["status"], "succeeded")

    def test_invalid_or_revoked_device_token_is_rejected(self):
        invalid = self.client.get(
            "/api/execution-bridge/commands/poll",
            headers={"Authorization": "Bearer " + "x" * 48},
        )
        self.assertEqual(invalid.status_code, 401)
        paired = self.pair_device()
        revoked = self.client.post(
            "/api/execution-bridge/devices/" + paired["device_id"] + "/revoke",
            headers=self.headers,
        )
        self.assertTrue(revoked.json()["revoked"])
        poll = self.client.get(
            "/api/execution-bridge/commands/poll",
            headers={"Authorization": "Bearer " + paired["device_token"]},
        )
        self.assertEqual(poll.status_code, 401)

    def test_ceo_routes_require_authentication(self):
        self.assertEqual(self.client.post("/api/execution-bridge/pairing/start").status_code, 401)
        self.assertEqual(self.client.get("/api/execution-bridge/devices").status_code, 401)


if __name__ == "__main__":
    unittest.main()
