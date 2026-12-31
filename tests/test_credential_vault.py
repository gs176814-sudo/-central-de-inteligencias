import base64, os, secrets, unittest
from unittest.mock import patch
from central.server import CentralStore
from central.credential_vault import (
    CredentialVaultError, delete_binance_credentials, encryption_key_ready,
    get_binance_credential_status, load_binance_credentials, save_binance_credentials,
)
def test_key():
    import secrets
    return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("ascii")
class CredentialVaultTests(unittest.TestCase):
    def setUp(self):
        self.store = CentralStore(":memory:")
        self.key = test_key()
    def test_refuses_missing_master_key(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(encryption_key_ready())
            with self.assertRaises(CredentialVaultError):
                save_binance_credentials(self.store, "api-key", "api-secret")
    def test_encrypts_and_round_trips_credentials(self):
        with patch.dict(os.environ, {"CENTRAL_CREDENTIAL_ENCRYPTION_KEY": self.key}, clear=True):
            status = save_binance_credentials(self.store, "api-key-value", "secret-value")
            stored = self.store.get_runtime_state("broker_credential:binance_spot")
            self.assertTrue(status["configured"])
            self.assertNotIn("api-key-value", str(stored))
            self.assertNotIn("secret-value", str(stored))
            self.assertEqual(load_binance_credentials(self.store), ("api-key-value", "secret-value"))
    def test_ciphertext_tampering_fails_closed(self):
        with patch.dict(os.environ, {"CENTRAL_CREDENTIAL_ENCRYPTION_KEY": self.key}, clear=True):
            save_binance_credentials(self.store, "api-key-value", "secret-value")
            stored = self.store.get_runtime_state("broker_credential:binance_spot")
            stored["ciphertext"] = base64.urlsafe_b64encode(b"tampered").decode("ascii")
            self.store.set_runtime_state("broker_credential:binance_spot", stored)
            with self.assertRaises(CredentialVaultError):
                load_binance_credentials(self.store)
    def test_delete_removes_usable_credentials(self):
        with patch.dict(os.environ, {"CENTRAL_CREDENTIAL_ENCRYPTION_KEY": self.key}, clear=True):
            save_binance_credentials(self.store, "api-key-value", "secret-value")
            status = delete_binance_credentials(self.store)
            self.assertFalse(status["configured"])
            with self.assertRaises(CredentialVaultError):
                load_binance_credentials(self.store)
    def test_invalid_master_key_length_fails_closed(self):
        with patch.dict(os.environ, {"CENTRAL_CREDENTIAL_ENCRYPTION_KEY": base64.urlsafe_b64encode(b"short").decode("ascii")}, clear=True):
            self.assertFalse(encryption_key_ready())
            with self.assertRaises(CredentialVaultError):
                save_binance_credentials(self.store, "api-key", "api-secret")

    def test_wrong_master_key_cannot_decrypt_existing_credentials(self):
        with patch.dict(os.environ, {"CENTRAL_CREDENTIAL_ENCRYPTION_KEY": self.key}, clear=True):
            save_binance_credentials(self.store, "api-key-value", "secret-value")
        wrong_key = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("ascii")
        with patch.dict(os.environ, {"CENTRAL_CREDENTIAL_ENCRYPTION_KEY": wrong_key}, clear=True):
            with self.assertRaises(CredentialVaultError):
                load_binance_credentials(self.store)

    def test_audit_events_do_not_contain_credential_values(self):
        with patch.dict(os.environ, {"CENTRAL_CREDENTIAL_ENCRYPTION_KEY": self.key}, clear=True):
            save_binance_credentials(self.store, "unique-api-key-marker", "unique-api-secret-marker")
            with self.store.session() as db:
                rows = db.execute("SELECT details FROM audit_log WHERE resource = 'broker_credentials'").fetchall()
            audit_text = str([row["details"] for row in rows])
            self.assertNotIn("unique-api-key-marker", audit_text)
            self.assertNotIn("unique-api-secret-marker", audit_text)

    def test_status_never_returns_credentials(self):
        with patch.dict(os.environ, {"CENTRAL_CREDENTIAL_ENCRYPTION_KEY": self.key}, clear=True):
            save_binance_credentials(self.store, "api-key-value", "secret-value")
            status = get_binance_credential_status(self.store)
            self.assertTrue(status["configured"])
            self.assertNotIn("api_key", status)
            self.assertNotIn("api_secret", status)
if __name__ == "__main__":
    unittest.main()
