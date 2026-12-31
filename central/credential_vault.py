"""Encrypted storage for single-operator broker credentials."""
from __future__ import annotations
import base64, json, os, secrets
from datetime import datetime, timezone
from typing import Any
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

STATE_KEY = "broker_credential:binance_spot"
AAD = b"central:ceo:binance_spot:v1"
KEY_ENV = "CENTRAL_CREDENTIAL_ENCRYPTION_KEY"

class CredentialVaultError(RuntimeError):
    """Credential storage is unavailable or ciphertext cannot be verified."""

def encryption_key_ready() -> bool:
    try:
        _encryption_key()
        return True
    except CredentialVaultError:
        return False

def _encryption_key() -> bytes:
    raw = os.getenv(KEY_ENV, "").strip()
    if not raw:
        raise CredentialVaultError(f"{KEY_ENV} não está configurada; o cofre permanece bloqueado.")
    try:
        key = base64.urlsafe_b64decode(raw.encode("ascii"))
    except (ValueError, UnicodeEncodeError) as exc:
        raise CredentialVaultError(f"{KEY_ENV} deve ser uma chave Base64 URL-safe válida.") from exc
    if len(key) != 32:
        raise CredentialVaultError(f"{KEY_ENV} deve decodificar exatamente 32 bytes (AES-256).")
    return key

def _validate_credentials(api_key: Any, api_secret: Any) -> tuple[str, str]:
    if not isinstance(api_key, str) or not isinstance(api_secret, str):
        raise ValueError("API Key e Secret são obrigatórias.")
    key, secret = api_key.strip(), api_secret.strip()
    if not key or not secret or len(key) > 256 or len(secret) > 512:
        raise ValueError("API Key ou Secret vazia ou acima do tamanho permitido.")
    if any(ord(char) < 32 for char in key + secret):
        raise ValueError("Credenciais contêm caracteres de controle inválidos.")
    return key, secret

def save_binance_credentials(store: Any, api_key: Any, api_secret: Any) -> dict[str, Any]:
    key, secret = _validate_credentials(api_key, api_secret)
    nonce = secrets.token_bytes(12)
    plaintext = json.dumps({"api_key": key, "api_secret": secret}, separators=(",", ":")).encode()
    ciphertext = AESGCM(_encryption_key()).encrypt(nonce, plaintext, AAD)
    state = {
        "venue": "binance_spot", "version": 1, "configured": True,
        "nonce": base64.urlsafe_b64encode(nonce).decode("ascii"),
        "ciphertext": base64.urlsafe_b64encode(ciphertext).decode("ascii"),
        "last_test_at": None, "last_test_status": "not_tested",
        "last_test_message": "Credenciais armazenadas; conexão ainda não testada.",
    }
    store.set_runtime_state(STATE_KEY, state)
    _audit(store, "broker_credentials_saved")
    return public_status(state)

def load_binance_credentials(store: Any) -> tuple[str, str]:
    state = store.get_runtime_state(STATE_KEY)
    if not isinstance(state, dict) or state.get("configured") is not True:
        raise CredentialVaultError("Nenhuma conexão pessoal Binance foi cadastrada.")
    if state.get("version") != 1:
        raise CredentialVaultError("Versão do cofre incompatível; credenciais não foram abertas.")
    try:
        nonce = base64.urlsafe_b64decode(state["nonce"].encode("ascii"))
        ciphertext = base64.urlsafe_b64decode(state["ciphertext"].encode("ascii"))
        plaintext = AESGCM(_encryption_key()).decrypt(nonce, ciphertext, AAD)
        payload = json.loads(plaintext.decode("utf-8"))
    except CredentialVaultError:
        raise
    except Exception as exc:
        raise CredentialVaultError("Não foi possível autenticar/descriptografar o registro. Verifique a chave do cofre.") from exc
    return _validate_credentials(payload.get("api_key"), payload.get("api_secret"))

def public_status(state: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(state, dict) or state.get("configured") is not True:
        return {"configured": False, "venue": "binance_spot", "mode": "read_only",
                "last_test_at": None, "last_test_status": "not_configured", "last_test_message": None}
    return {"configured": True, "venue": "binance_spot", "mode": "read_only",
            "last_test_at": state.get("last_test_at"),
            "last_test_status": state.get("last_test_status", "not_tested"),
            "last_test_message": state.get("last_test_message")}

def get_binance_credential_status(store: Any) -> dict[str, Any]:
    return public_status(store.get_runtime_state(STATE_KEY))

def record_binance_test(store: Any, success: bool, message: str) -> dict[str, Any]:
    state = store.get_runtime_state(STATE_KEY) or {}
    if state.get("configured") is not True:
        raise CredentialVaultError("Nenhuma conexão pessoal Binance foi cadastrada.")
    state["last_test_at"] = datetime.now(timezone.utc).isoformat()
    state["last_test_status"] = "connected" if success else "error"
    state["last_test_message"] = " ".join(str(message).split())[:300]
    store.set_runtime_state(STATE_KEY, state)
    _audit(store, "broker_connection_test_succeeded" if success else "broker_connection_test_failed")
    return public_status(state)

def delete_binance_credentials(store: Any) -> dict[str, Any]:
    store.set_runtime_state(STATE_KEY, {"venue": "binance_spot", "version": 1, "configured": False,
        "nonce": "", "ciphertext": "", "last_test_at": datetime.now(timezone.utc).isoformat(),
        "last_test_status": "disconnected", "last_test_message": "Credenciais removidas do cofre."})
    _audit(store, "broker_credentials_deleted")
    return public_status(None)

def _audit(store: Any, event: str) -> None:
    details = json.dumps({"venue": "binance_spot", "credential_values_logged": False}, separators=(",", ":"))
    now = datetime.now(timezone.utc).isoformat()
    store.initialize()
    with store.session() as db:
        db.execute("INSERT INTO audit_log(event, resource, record_id, occurred_at, details) VALUES (?, ?, ?, ?, ?)",
                   (event, "broker_credentials", "binance_spot", now, details))
