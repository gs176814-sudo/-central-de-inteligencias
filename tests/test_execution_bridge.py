import unittest
from unittest.mock import patch

from central.server import CentralStore
from central.execution_bridge import (
    ExecutionBridgeError,
    authenticate_device,
    complete_pairing,
    create_ping_command,
    finish_command,
    list_commands,
    list_devices,
    poll_command,
    revoke_device,
    start_pairing,
)
from local.execution_bridge.bridge import BridgeClient, handle_command


class ExecutionBridgeTests(unittest.TestCase):
    def setUp(self):
        self.store = CentralStore(":memory:")

    def pair(self):
        pairing = start_pairing(self.store)
        device = complete_pairing(self.store, pairing["pairing_code"], "PC de teste")
        return pairing, device

    def test_pairing_code_is_single_use_and_device_token_is_not_stored(self):
        pairing, device = self.pair()
        self.assertEqual(device["status"], "active")
        self.assertNotIn(device["device_token"], str(list_devices(self.store)))
        authenticated = authenticate_device(self.store, device["device_token"])
        self.assertEqual(authenticated["id"], device["device_id"])
        with self.assertRaises(ExecutionBridgeError):
            complete_pairing(self.store, pairing["pairing_code"], "Segundo dispositivo")

    def test_expired_pairing_code_is_rejected(self):
        pairing = start_pairing(self.store)
        with self.store.session() as db:
            db.execute(
                "UPDATE execution_bridge_pairings SET expires_at = '2000-01-01T00:00:00+00:00' WHERE code_hash = ?",
                (__import__("hashlib").sha256(pairing["pairing_code"].encode()).hexdigest(),),
            )
        with self.assertRaises(ExecutionBridgeError):
            complete_pairing(self.store, pairing["pairing_code"], "PC expirado")

    def test_ping_command_is_claimed_and_completed_by_paired_device(self):
        _, device = self.pair()
        queued = create_ping_command(self.store, device["device_id"])
        authenticated = authenticate_device(self.store, device["device_token"])
        command = poll_command(self.store, authenticated)
        self.assertEqual(command["id"], queued["id"])
        self.assertEqual(command["command"], "ping")
        self.assertIsNone(poll_command(self.store, authenticated))
        result = finish_command(
            self.store, authenticated, command["id"],
            {"status": "succeeded", "message": "Ponte local ativa."},
        )
        self.assertEqual(result["status"], "succeeded")
        self.assertEqual(list_commands(self.store, device["device_id"])[0]["result"]["status"], "succeeded")

    def test_command_result_rejects_unexpected_fields_and_replay(self):
        _, device = self.pair()
        queued = create_ping_command(self.store, device["device_id"])
        authenticated = authenticate_device(self.store, device["device_token"])
        command = poll_command(self.store, authenticated)
        with self.assertRaises(ValueError):
            finish_command(self.store, authenticated, command["id"], {"status": "succeeded", "secret": "no"})
        finish_command(self.store, authenticated, command["id"], {"status": "failed", "message": "not supported"})
        with self.assertRaises(ExecutionBridgeError):
            finish_command(self.store, authenticated, command["id"], {"status": "succeeded", "message": "replay"})

    def test_revoked_device_cannot_poll_or_finish(self):
        _, device = self.pair()
        create_ping_command(self.store, device["device_id"])
        authenticated = authenticate_device(self.store, device["device_token"])
        self.assertTrue(revoke_device(self.store, device["device_id"]))
        with self.assertRaises(ExecutionBridgeError):
            poll_command(self.store, authenticated)
        with self.assertRaises(ExecutionBridgeError):
            authenticate_device(self.store, device["device_token"])
        self.assertFalse(revoke_device(self.store, device["device_id"]))

    def test_pending_command_queue_is_bounded_per_device(self):
        _, device = self.pair()
        for _ in range(5):
            create_ping_command(self.store, device["device_id"])
        with self.assertRaises(ExecutionBridgeError):
            create_ping_command(self.store, device["device_id"])

    def test_claimed_command_cannot_be_completed_after_expiry(self):
        _, device = self.pair()
        queued = create_ping_command(self.store, device["device_id"])
        authenticated = authenticate_device(self.store, device["device_token"])
        command = poll_command(self.store, authenticated)
        with self.store.session() as db:
            db.execute(
                "UPDATE execution_bridge_commands SET expires_at = '2000-01-01T00:00:00+00:00' WHERE id = ?",
                (queued["id"],),
            )
        with self.assertRaises(ExecutionBridgeError):
            finish_command(
                self.store, authenticated, command["id"],
                {"status": "succeeded", "message": "late result"},
            )

    def test_local_client_rejects_insecure_remote_transport(self):
        with self.assertRaises(ValueError):
            BridgeClient("http://central.example.com")
        with self.assertRaises(ValueError):
            BridgeClient("https://user:pass@central.example.com")
        self.assertEqual(BridgeClient("https://central.example.com").server_url, "https://central.example.com")
        self.assertEqual(BridgeClient("http://127.0.0.1:8000").server_url, "http://127.0.0.1:8000")

    def test_local_client_only_handles_ping_and_rejects_unknown_commands(self):
        class FakeClient:
            def __init__(self):
                self.finished = []
            def finish(self, command_id, status, message):
                self.finished.append((command_id, status, message))
                return {"id": command_id, "status": status}
        client = FakeClient()
        result = handle_command(client, {"id": "cmd-1", "command": "ping"})
        self.assertEqual(result["status"], "succeeded")
        result = handle_command(client, {"id": "cmd-2", "command": "place_order"})
        self.assertEqual(result["status"], "failed")
        self.assertEqual([x[1] for x in client.finished], ["succeeded", "failed"])


if __name__ == "__main__":
    unittest.main()
