import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from central.server import app, configured_store


TOKEN = "test-token-that-is-long-enough-123456"


class ManagerChatApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "CENTRAL_API_TOKEN": TOKEN,
            "CENTRAL_DATABASE_PATH": str(Path(self.temp.name) / "manager-chat.sqlite3"),
        }, clear=True)
        self.env.start()
        self.client = TestClient(app, base_url="https://example.test")
        self.headers = {"Authorization": "Bearer " + TOKEN}
        self.conversation_id = "conversation-test-001"

    def tearDown(self):
        self.client.close()
        self.env.stop()
        self.temp.cleanup()

    def test_chat_persists_user_and_manager_reply_without_changing_snapshot_revision(self):
        configured_store().create_record("projects", {
            "name": "Central de Inteligências",
            "goal": "Coordenar agentes e entregar relatórios ao CEO.",
        })
        initial = self.client.get("/api/snapshot", headers=self.headers)
        self.assertEqual(initial.status_code, 200)
        initial_revision = initial.json()["revision"]

        provider_result = {
            "agent": "Gerente-Geral • Orquestrador",
            "status": "concluído",
            "provider": "Groq",
            "model": "test-model",
            "finding": "Recebi sua solicitação. Vou separar evidências, riscos e próximos passos.",
        }
        with patch("central.server.resolve_provider", return_value="groq"), \
             patch("central.server.provider_model", return_value="test-model"), \
             patch("central.server.call_compatible", return_value=provider_result) as call:
            response = self.client.post(
                "/api/chat",
                json={"conversation_id": self.conversation_id, "message": "Analise a prioridade do projeto."},
                headers=self.headers,
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "completed")
        self.assertEqual(response.json()["provider"], "Groq")
        self.assertEqual(call.call_args.args[0], "groq")
        provider_payload = json.loads(call.call_args.args[1].decode("utf-8"))
        context_message = provider_payload["messages"][1]["content"]
        self.assertIn("CONTEXTO INTERNO DA CENTRAL", context_message)
        self.assertIn("Central de Inteligências", context_message)
        self.assertIn("Coordenar agentes", context_message)

        history = self.client.get(
            "/api/chat/history",
            params={"conversation_id": self.conversation_id},
            headers=self.headers,
        )
        self.assertEqual(history.status_code, 200)
        items = history.json()["items"]
        self.assertEqual([item["role"] for item in items], ["user", "assistant"])
        self.assertEqual(items[0]["content"], "Analise a prioridade do projeto.")
        self.assertIn("evidências", items[1]["content"])

        after = self.client.get("/api/snapshot", headers=self.headers)
        self.assertEqual(after.json()["revision"], initial_revision)
        audit = configured_store().audit_events()
        self.assertEqual(
            [event["event"] for event in audit],
            ["created", "manager_chat_message_created", "manager_chat_message_created"],
        )

    def test_chat_history_is_isolated_by_conversation(self):
        store = configured_store()
        store.list_chat_messages(self.conversation_id)
        store.create_chat_message(self.conversation_id, "user", "Mensagem da conversa A.")
        other_id = "conversation-test-002"
        store.create_chat_message(other_id, "user", "Mensagem da conversa B.")

        response = self.client.get(
            "/api/chat/history",
            params={"conversation_id": self.conversation_id},
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["content"] for item in response.json()["items"]],
                         ["Mensagem da conversa A."])

    def test_chat_records_user_message_when_no_provider_is_configured(self):
        with patch("central.server.resolve_provider", return_value=None):
            response = self.client.post(
                "/api/chat",
                json={"conversation_id": self.conversation_id, "message": "Olá, gerente."},
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "unavailable")
        history = self.client.get(
            "/api/chat/history",
            params={"conversation_id": self.conversation_id},
            headers=self.headers,
        )
        self.assertEqual([item["role"] for item in history.json()["items"]],
                         ["user", "assistant"])
        self.assertEqual(history.json()["items"][1]["status"], "unavailable")

    def test_chat_requires_ceo_authentication(self):
        response = self.client.post(
            "/api/chat",
            json={"conversation_id": self.conversation_id, "message": "Olá."},
        )
        self.assertEqual(response.status_code, 401)

    def test_chat_validates_conversation_id_and_message_length(self):
        invalid_id = self.client.post(
            "/api/chat", json={"conversation_id": "bad", "message": "Olá."},
            headers=self.headers,
        )
        self.assertEqual(invalid_id.status_code, 422)
        empty_message = self.client.post(
            "/api/chat", json={"conversation_id": self.conversation_id, "message": "   "},
            headers=self.headers,
        )
        self.assertEqual(empty_message.status_code, 422)


if __name__ == "__main__":
    unittest.main()
