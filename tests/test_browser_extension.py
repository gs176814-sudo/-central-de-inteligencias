import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "extension" / "chrome-control"


def test_manifest_is_mv3_and_uses_only_minimum_permissions():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["manifest_version"] == 3
    assert set(manifest["permissions"]) <= {"activeTab", "scripting", "storage", "tabs", "alarms"}
    assert "debugger" not in manifest["permissions"]
    assert manifest["host_permissions"] == ["https://central-de-inteligencias-2vea.onrender.com/*"]


def test_service_worker_requires_explicitly_authorized_active_tab_and_origin():
    worker = (ROOT / "service_worker.js").read_text(encoding="utf-8")
    for marker in ("authorizedTabId", "authorizedOrigin", "allowedOrigins", "command.origin",
                   "chrome.tabs.query({active:true,lastFocusedWindow:true})",
                   "chrome.tabs.sendMessage", "chrome.tabs.update"):
        assert marker in worker
    assert "eval(" not in worker and "new Function(" not in worker


def test_content_script_blocks_sensitive_targets_and_form_submission():
    content = (ROOT / "content.js").read_text(encoding="utf-8")
    for marker in ("password", "senha", "token", "withdraw", "saque", "transfer",
                   "order", "ordem", "pix", "checkout", "Envio de formulário bloqueado",
                   "Somente campos comuns de texto"):
        assert marker in content
    assert "el.click()" in content
    assert "eval(" not in content and "new Function(" not in content


def test_popup_requires_pairing_and_explicit_tab_authorization():
    popup = (ROOT / "popup.html").read_text(encoding="utf-8")
    script = (ROOT / "popup.js").read_text(encoding="utf-8")
    assert 'id="pair"' in popup
    assert 'id="authorize"' in popup
    assert "device_token" in script
    assert "chrome.scripting.executeScript" in script
    assert "CENTRAL_START_POLL" in script


def test_central_ui_exposes_pairing_devices_queue_and_audit_history():
    html = (Path(__file__).resolve().parents[1] / "central" / "web" / "index.html").read_text(encoding="utf-8")
    for marker in ('data-page="browser"', 'id="browserCreatePairing"', 'id="browserDevices"',
                   'id="browserQueueCommand"', 'id="browserCommandHistory"',
                   "/api/browser/pairing/start", "/api/browser/commands"):
        assert marker in html
