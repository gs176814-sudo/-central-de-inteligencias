import tempfile
import unittest
from pathlib import Path

from central.server import CentralStore, RESOURCES


class CentralStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = CentralStore(Path(self.temp.name) / "central.sqlite3")

    def tearDown(self):
        self.temp.cleanup()

    def test_persists_records_between_store_instances(self):
        created = self.store.create_record("tasks", {"title": "Auditar projeto"})
        reopened = CentralStore(self.store.database_path)
        items = reopened.list_records("tasks")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["id"], created["id"])
        self.assertEqual(items[0]["title"], "Auditar projeto")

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

    def test_rejects_unknown_resource(self):
        with self.assertRaises(ValueError):
            self.store.list_records("secrets")

    def test_allowed_resources_are_explicit(self):
        self.assertEqual(RESOURCES, {"agents", "tasks", "projects", "approvals", "memory"})


if __name__ == "__main__":
    unittest.main()
