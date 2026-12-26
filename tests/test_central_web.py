from pathlib import Path
import unittest

class WebMvpTests(unittest.TestCase):
    def setUp(self):
        self.path = Path(__file__).resolve().parents[1] / "central" / "web" / "index.html"
        self.html = self.path.read_text(encoding="utf-8")

    def test_dashboard_is_standalone_and_portuguese(self):
        self.assertIn('<html lang="pt-BR">', self.html)
        self.assertIn("<title>Central de Inteligências</title>", self.html)
        self.assertIn("localStorage", self.html)

    def test_external_execution_is_explicitly_disabled(self):
        self.assertIn("Nenhuma ordem ou operação é enviada", self.html)
        self.assertIn("não autentica o CEO", self.html)
        self.assertIn("SEM APIs CONECTADAS", self.html)

    def test_core_workflows_are_present(self):
        for marker in ("taskForm", "agentForm", "approvalForm", "memoryForm", "projectForm", "exportData"):
            with self.subTest(marker=marker):
                self.assertIn(marker, self.html)

    def test_no_remote_script_or_stylesheet_dependencies(self):
        self.assertNotIn("<script src=", self.html)
        self.assertNotIn('<link rel="stylesheet" href="http', self.html)

if __name__ == "__main__":
    unittest.main()
