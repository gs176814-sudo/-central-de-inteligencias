import base64
import os
import secrets
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from central.server import app, CentralStore


class PersonalBinanceConnectionApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database = str(Path(self.temp.name) / "central.sqlite3")
        self.token = "ceo-test-token-" + secrets.token_hex(24)
        self.master_key = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("ascii")
        self.env = patch.dict(os.environ, {
            "CENTRAL_API_TOKEN": self.token,
            "CENTRAL_DATABASE_PATH": self.database,
            "CENTRAL_CREDENTIAL_ENCRYPTION_KEY": self.master_key,
        }, clear=True)
        self.env.start()
        self.client = TestClient(app)
        self.headers = {"Authorization": "Bearer " + self.token}

    def tearDown(self):
        self.client.close()
        self.env.stop()
        self.temp.cleanup()

    def test_save_status_and_delete_credentials_without_returning_secret(self):
        payload = {"api_key": "sample-api-key", "api_secret": "sample-api-secret"}
        saved = self.client.post(
            "/api/exchange/binance/spot/credentials",
            json=payload, headers=self.headers,
        )
        self.assertEqual(saved.status_code, 200)
        self.assertTrue(saved.json()["configured"])
        self.assertNotIn("sample-api-key", saved.text)
        self.assertNotIn("sample-api-secret", saved.text)

        store = CentralStore(self.database)
        stored = store.get_runtime_state("broker_credential:binance_spot")
        self.assertNotIn("sample-api-key", str(stored))
        self.assertNotIn("sample-api-secret", str(stored))

        status = self.client.get("/api/exchange/binance/spot/status", headers=self.headers)
        self.assertEqual(status.status_code, 200)
        self.assertTrue(status.json()["configured"])
        self.assertNotIn("api_key", status.json())
        self.assertNotIn("api_secret", status.json())

        deleted = self.client.delete(
            "/api/exchange/binance/spot/credentials", headers=self.headers,
        )
        self.assertEqual(deleted.status_code, 200)
        self.assertFalse(deleted.json()["configured"])

    def test_rejects_extra_credential_fields(self):
        response = self.client.post(
            "/api/exchange/binance/spot/credentials",
            json={"api_key": "key", "api_secret": "secret", "email": "private@example.test"},
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 422)

    def test_missing_master_key_blocks_credential_submission(self):
        os.environ.pop("CENTRAL_CREDENTIAL_ENCRYPTION_KEY", None)
        response = self.client.post(
            "/api/exchange/binance/spot/credentials",
            json={"api_key": "key", "api_secret": "secret"},
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 503)
        self.assertIn("CENTRAL_CREDENTIAL_ENCRYPTION_KEY", response.json()["detail"])

    def test_unauthenticated_user_cannot_save_credentials(self):
        response = self.client.post(
            "/api/exchange/binance/spot/credentials",
            json={"api_key": "key", "api_secret": "secret"},
        )
        self.assertEqual(response.status_code, 401)


if __name__ == "__main__":
    unittest.main()
