import json
from pathlib import Path


EXTENSION_DIR = Path(__file__).resolve().parents[1] / "browser_extension"


def test_browser_extension_manifest_uses_minimal_manifest_v3_permissions():
    manifest = json.loads((EXTENSION_DIR / "manifest.json").read_text(encoding="utf-8"))

    assert manifest["manifest_version"] == 3
    assert set(manifest["permissions"]) <= {"activeTab", "scripting", "storage", "tabs"}
    assert "debugger" not in manifest["permissions"]
    assert "host_permissions" not in manifest


def test_browser_extension_limits_actions_and_blocks_sensitive_controls():
    content = (EXTENSION_DIR / "content.js").read_text(encoding="utf-8")

    worker = (EXTENSION_DIR / "service_worker.js").read_text(encoding="utf-8")
    assert 'new Set(["click", "type"])' in worker
    assert "password|passwd|senha" in content
    assert "withdraw|saque" in content
    assert "order|ordem" in content
    assert "el.click()" in content
    assert "el.dispatchEvent(new Event(\"input\"" in content
    assert "eval(" not in content
    assert "new Function(" not in content


def test_browser_extension_does_not_submit_forms_or_type_into_sensitive_fields():
    content = (EXTENSION_DIR / "content.js").read_text(encoding="utf-8")

    assert "Envio de formulário não é permitido." in content
    assert 'input[type=password]' in content
    assert 'input[type=email]' in content
    assert 'input[type=number]' in content
    assert "O formulário não foi enviado." in content


def test_browser_extension_popup_exposes_only_explicit_local_actions():
    popup = (EXTENSION_DIR / "popup.html").read_text(encoding="utf-8")
    script = (EXTENSION_DIR / "popup.js").read_text(encoding="utf-8")
    worker = (EXTENSION_DIR / "service_worker.js").read_text(encoding="utf-8")

    assert 'id="click"' in popup
    assert 'id="type"' in popup
    assert "central-browser-control" in script
    assert "chrome.scripting.executeScript" in worker
    assert "chrome.tabs.sendMessage" in worker
