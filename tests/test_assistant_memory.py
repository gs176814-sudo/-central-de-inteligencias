import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from central.server import CentralStore, app, configured_store


TOKEN = "test-token-that-is-long-enough-123456"


class AssistantMemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = CentralStore(Path(self.temp.name) / "memory.sqlite3")

    def tearDown(self):
        self.temp.cleanup()

    def test_memory_is_versioned_and_append_audited(self):
        first = self.store.upsert_assistant_memory({
            "key": "project.central.status",
            "category": "project",
            "title": "Central status",
            "content": "Primeiro estado confirmado.",
            "summary": "Checkpoint inicial.",
            "source": "test",
        })
        second = self.store.upsert_assistant_memory({
            "key": "project.central.status",
            "category": "project",
            "title": "Central status",
            "content": "Estado atualizado.",
            "summary": "Checkpoint atualizado.",
            "source": "test",
        })
        self.assertEqual(first["version"], 1)
        self.assertEqual(second["version"], 2)
        self.assertEqual(second["id"], first["id"])
        self.assertEqual(self.store.get_assistant_memory("project.central.status")["content"],
                         "Estado atualizado.")
        history = self.store.list_assistant_memory_events("project.central.status")
        self.assertEqual([item["version"] for item in history], [2, 1])
        self.assertEqual([item["event_type"] for item in history], ["updated", "created"])

    def test_memory_isolated_from_dashboard_snapshot_and_records(self):
        self.store.create_record("tasks", {"title": "Não apagar"})
        revision = self.store.get_snapshot_state()["revision"]
        self.store.upsert_assistant_memory({
            "key": "project.central.scope",
            "category": "project",
            "title": "Escopo",
            "content": "Memória fora do snapshot.",
        })
        self.assertEqual(self.store.get_snapshot_state()["revision"], revision)
        empty_snapshot = {
            "agents": [], "tasks": [], "projects": [], "approvals": [], "memory": [],
        }
        self.store.replace_snapshot(empty_snapshot, expected_revision=revision)
        self.assertEqual(self.store.get_assistant_memory("project.central.scope")["content"],
                         "Memória fora do snapshot.")
        self.assertEqual(self.store.list_records("tasks"), [])

    def test_archived_memory_is_hidden_from_default_list(self):
        self.store.upsert_assistant_memory({
            "key": "archive.example",
            "category": "project",
            "title": "Arquivo",
            "content": "Conteúdo arquivado.",
            "status": "archived",
        })
        self.assertEqual(self.store.list_assistant_memory(), [])
        self.assertEqual(len(self.store.list_assistant_memory(include_archived=True)), 1)

    def test_rejects_invalid_memory_keys_and_status(self):
        with self.assertRaises(ValueError):
            self.store.upsert_assistant_memory({
                "key": "Invalid Key", "category": "x", "title": "Título",
                "content": "Conteúdo",
            })
        with self.assertRaises(ValueError):
            self.store.upsert_assistant_memory({
                "key": "valid.key", "category": "x", "title": "Título",
                "content": "Conteúdo", "status": "deleted",
            })


class AssistantMemoryApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "CENTRAL_API_TOKEN": TOKEN,
            "CENTRAL_DATABASE_PATH": str(Path(self.temp.name) / "api.sqlite3"),
        }, clear=True)
        self.env.start()
        self.client = TestClient(app, base_url="https://example.test")
        self.headers = {"Authorization": "Bearer " + TOKEN}

    def tearDown(self):
        self.client.close()
        self.env.stop()
        self.temp.cleanup()

    def test_memory_api_requires_ceo_authentication(self):
        response = self.client.get("/api/assistant-memory")
        self.assertEqual(response.status_code, 401)

    def test_memory_api_saves_reads_and_exposes_version_history(self):
        payload = {
            "key": "project.central.continuity",
            "category": "project",
            "title": "Continuidade da Central",
            "content": "Estado persistente entre conversas.",
            "summary": "Teste de memória.",
            "source": "test",
        }
        created = self.client.post("/api/assistant-memory", json=payload, headers=self.headers)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.json()["version"], 1)
        payload["content"] = "Estado atualizado."
        updated = self.client.post("/api/assistant-memory", json=payload, headers=self.headers)
        self.assertEqual(updated.status_code, 201)
        self.assertEqual(updated.json()["version"], 2)

        loaded = self.client.get("/api/assistant-memory/project.central.continuity",
                                 headers=self.headers)
        self.assertEqual(loaded.status_code, 200)
        self.assertEqual(loaded.json()["content"], "Estado atualizado.")
        history = self.client.get("/api/assistant-memory/project.central.continuity/history",
                                  headers=self.headers)
        self.assertEqual(history.status_code, 200)
        self.assertEqual([item["version"] for item in history.json()["items"]], [2, 1])

    def test_memory_api_rejects_invalid_payload(self):
        response = self.client.post("/api/assistant-memory", json={
            "key": "bad key", "category": "project", "title": "Invalid",
            "content": "Must be rejected.",
        }, headers=self.headers)
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
