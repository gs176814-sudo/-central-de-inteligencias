import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "extension" / "chrome-control"


class BrowserExtensionContractTests(unittest.TestCase):
    def test_manifest_is_mv3_and_uses_only_minimum_permissions(self):
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["manifest_version"], 3)
        self.assertLessEqual(set(manifest["permissions"]), {"activeTab", "scripting", "storage", "tabs", "alarms"})
        self.assertNotIn("debugger", manifest["permissions"])
        self.assertEqual(manifest["host_permissions"], ["https://central-de-inteligencias-2vea.onrender.com/*"])

    def test_service_worker_requires_explicitly_authorized_active_tab_and_origin(self):
        worker = (ROOT / "service_worker.js").read_text(encoding="utf-8")
        for marker in ("authorizedTabId", "authorizedOrigin", "allowedOrigins", "command.origin", "startedCommandIds",
                       "chrome.tabs.query({active:true,lastFocusedWindow:true})",
                       "chrome.tabs.sendMessage", "chrome.tabs.update"):
            with self.subTest(marker=marker):
                self.assertIn(marker, worker)
        self.assertNotIn("eval(", worker)
        self.assertNotIn("new Function(", worker)

    def test_content_script_blocks_sensitive_targets_and_form_submission(self):
        content = (ROOT / "content.js").read_text(encoding="utf-8")
        for marker in ("password", "senha", "token", "withdraw", "saque", "transfer",
                       "order", "ordem", "pix", "checkout", "Envio de formulário bloqueado",
                       "Somente campos comuns de texto"):
            with self.subTest(marker=marker):
                self.assertIn(marker, content)
        self.assertIn("el.click()", content)
        self.assertNotIn("eval(", content)
        self.assertNotIn("new Function(", content)

    def test_popup_requires_pairing_and_explicit_tab_authorization(self):
        popup = (ROOT / "popup.html").read_text(encoding="utf-8")
        script = (ROOT / "popup.js").read_text(encoding="utf-8")
        self.assertIn('id="pair"', popup)
        self.assertIn('id="authorize"', popup)
        self.assertIn("device_token", script)
        self.assertIn("chrome.scripting.executeScript", script)
        self.assertIn("CENTRAL_START_POLL", script)

    def test_central_ui_exposes_pairing_devices_queue_and_audit_history(self):
        html = (Path(__file__).resolve().parents[1] / "central" / "web" / "index.html").read_text(encoding="utf-8")
        for marker in ('data-page="browser"', 'id="browserCreatePairing"', 'id="browserDevices"',
                       'id="browserQueueCommand"', 'id="browserCommandHistory"',
                       "/api/browser/pairing/start", "/api/browser/commands"):
            with self.subTest(marker=marker):
                self.assertIn(marker, html)


if __name__ == "__main__":
    unittest.main()
