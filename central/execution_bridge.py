"""Paired local execution bridge transport.

This first iteration supports pairing, heartbeat and a harmless ping command only.
It deliberately has no broker credential handling and no order/trading operation.
"""
from __future__ import annotations

import hashlib
import json
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(value: datetime | None = None) -> str:
    return (value or _now()).isoformat()


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class ExecutionBridgeError(RuntimeError):
    pass


MAX_PENDING_COMMANDS_PER_DEVICE = 5


def start_pairing(store: Any) -> dict[str, str]:
    code = secrets.token_urlsafe(32)
    now = _now()
    expires = now + timedelta(minutes=5)
    store.initialize()
    with store.session() as db:
        db.execute("DELETE FROM execution_bridge_pairings WHERE consumed_at IS NULL OR expires_at <= ?", (_iso(now),))
        db.execute(
            "INSERT INTO execution_bridge_pairings(code_hash, created_at, expires_at, consumed_at) VALUES (?, ?, ?, NULL)",
            (_digest(code), _iso(now), _iso(expires)),
        )
    _audit(store, "execution_bridge_pairing_started", None)
    return {"pairing_code": code, "expires_at": _iso(expires), "ttl_seconds": 300}


def complete_pairing(store: Any, pairing_code: Any, device_label: Any) -> dict[str, Any]:
    if not isinstance(pairing_code, str) or not pairing_code or len(pairing_code) > 128:
        raise ValueError("Código de pareamento inválido.")
    if not isinstance(device_label, str) or not device_label.strip() or len(device_label.strip()) > 80:
        raise ValueError("Nome do dispositivo inválido.")
    code_hash = _digest(pairing_code)
    now = _now()
    device_id = str(uuid.uuid4())
    device_token = secrets.token_urlsafe(48)
    token_hash = _digest(device_token)
    store.initialize()
    with store.session() as db:
        row = db.execute(
            "SELECT code_hash, expires_at, consumed_at FROM execution_bridge_pairings WHERE code_hash = ?",
            (code_hash,),
        ).fetchone()
        if not row or row["consumed_at"] is not None or row["expires_at"] <= _iso(now):
            raise ExecutionBridgeError("Código expirado, inválido ou já utilizado.")
        consumed = db.execute(
            "UPDATE execution_bridge_pairings SET consumed_at = ? WHERE code_hash = ? AND consumed_at IS NULL",
            (_iso(now), code_hash),
        )
        if consumed.rowcount != 1:
            raise ExecutionBridgeError("Código de pareamento já utilizado.")
        db.execute(
            "INSERT INTO execution_bridge_devices(id, label, token_hash, status, created_at, last_seen_at, revoked_at) "
            "VALUES (?, ?, ?, 'active', ?, NULL, NULL)",
            (device_id, device_label.strip(), token_hash, _iso(now)),
        )
    _audit(store, "execution_bridge_device_paired", device_id)
    # The raw device token is returned exactly once and is never stored server-side.
    return {"device_id": device_id, "device_token": device_token, "status": "active"}


def authenticate_device(store: Any, token: Any) -> dict[str, Any]:
    if not isinstance(token, str) or len(token) < 32 or len(token) > 256:
        raise ExecutionBridgeError("Token do dispositivo inválido.")
    store.initialize()
    with store.session() as db:
        row = db.execute(
            "SELECT id, label, status FROM execution_bridge_devices WHERE token_hash = ?",
            (_digest(token),),
        ).fetchone()
        if not row or row["status"] != "active":
            raise ExecutionBridgeError("Dispositivo não pareado ou revogado.")
        now = _iso()
        db.execute(
            "UPDATE execution_bridge_devices SET last_seen_at = ? WHERE id = ? AND status = 'active'",
            (now, row["id"]),
        )
    return {"id": row["id"], "label": row["label"], "status": row["status"], "last_seen_at": now}


def create_ping_command(store: Any, device_id: str) -> dict[str, Any]:
    now = _now()
    command_id = str(uuid.uuid4())
    expires = now + timedelta(seconds=60)
    store.initialize()
    with store.session() as db:
        device = db.execute(
            "SELECT id FROM execution_bridge_devices WHERE id = ? AND status = 'active'",
            (device_id,),
        ).fetchone()
        if not device:
            raise ExecutionBridgeError("Dispositivo local não está ativo.")
        pending = db.execute(
            "SELECT COUNT(*) AS total FROM execution_bridge_commands "
            "WHERE device_id = ? AND status IN ('queued', 'claimed') AND expires_at > ?",
            (device_id, _iso(now)),
        ).fetchone()
        if int(pending["total"] or 0) >= MAX_PENDING_COMMANDS_PER_DEVICE:
            raise ExecutionBridgeError("Fila local cheia; aguarde os comandos pendentes expirarem ou serem concluídos.")
        db.execute(
            "INSERT INTO execution_bridge_commands(id, device_id, command_type, payload, status, created_at, expires_at, claimed_at, completed_at, result) "
            "VALUES (?, ?, 'ping', '{}', 'queued', ?, ?, NULL, NULL, NULL)",
            (command_id, device_id, _iso(now), _iso(expires)),
        )
    _audit(store, "execution_bridge_ping_queued", device_id)
    return {"id": command_id, "command": "ping", "status": "queued", "expires_at": _iso(expires)}


def poll_command(store: Any, device: dict[str, Any]) -> dict[str, Any] | None:
    now = _now()
    store.initialize()
    with store.session() as db:
        active = db.execute(
            "SELECT id FROM execution_bridge_devices WHERE id = ? AND status = 'active'",
            (device["id"],),
        ).fetchone()
        if not active:
            raise ExecutionBridgeError("Dispositivo local revogado ou inativo.")
        db.execute(
            "UPDATE execution_bridge_commands SET status = 'expired' "
            "WHERE device_id = ? AND status IN ('queued', 'claimed') AND expires_at <= ?",
            (device["id"], _iso(now)),
        )
        row = db.execute(
            "SELECT id, command_type, payload, expires_at FROM execution_bridge_commands "
            "WHERE device_id = ? AND status = 'queued' AND expires_at > ? "
            "ORDER BY created_at, id LIMIT 1",
            (device["id"], _iso(now)),
        ).fetchone()
        if not row:
            return None
        cursor = db.execute(
            "UPDATE execution_bridge_commands SET status = 'claimed', claimed_at = ? "
            "WHERE id = ? AND device_id = ? AND status = 'queued' "
            "AND EXISTS (SELECT 1 FROM execution_bridge_devices "
            "WHERE id = ? AND status = 'active')",
            (_iso(now), row["id"], device["id"], device["id"]),
        )
        if cursor.rowcount != 1:
            return None
    return {
        "id": row["id"],
        "command": row["command_type"],
        "payload": json.loads(row["payload"]),
        "expires_at": row["expires_at"],
    }


def finish_command(store: Any, device: dict[str, Any], command_id: Any, result: Any) -> dict[str, Any]:
    if not isinstance(command_id, str) or len(command_id) > 64:
        raise ValueError("Identificador de comando inválido.")
    if not isinstance(result, dict) or set(result) - {"status", "message"}:
        raise ValueError("Resultado contém campos não permitidos.")
    status = result.get("status")
    if status not in {"succeeded", "failed"}:
        raise ValueError("Status do resultado inválido.")
    message = result.get("message", "")
    if not isinstance(message, str) or len(message) > 500:
        raise ValueError("Mensagem de resultado inválida.")
    encoded = json.dumps({"status": status, "message": message}, ensure_ascii=False, separators=(",", ":"))
    now = _iso()
    store.initialize()
    with store.session() as db:
        cursor = db.execute(
            "UPDATE execution_bridge_commands SET status = ?, completed_at = ?, result = ? "
            "WHERE id = ? AND device_id = ? AND status = 'claimed' AND expires_at > ? "
            "AND EXISTS (SELECT 1 FROM execution_bridge_devices "
            "WHERE id = ? AND status = 'active')",
            (status, now, encoded, command_id, device["id"], now, device["id"]),
        )
        if cursor.rowcount != 1:
            raise ExecutionBridgeError("Comando não está reservado por este dispositivo ou já foi concluído.")
    _audit(store, "execution_bridge_command_" + status, device["id"])
    return {"id": command_id, "status": status, "completed_at": now}


def list_devices(store: Any) -> list[dict[str, Any]]:
    store.initialize()
    with store.session() as db:
        rows = db.execute(
            "SELECT id, label, status, created_at, last_seen_at, revoked_at "
            "FROM execution_bridge_devices ORDER BY created_at DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def list_commands(store: Any, device_id: str, limit: int = 50) -> list[dict[str, Any]]:
    limit = max(1, min(int(limit), 100))
    store.initialize()
    with store.session() as db:
        rows = db.execute(
            "SELECT id, command_type, status, created_at, expires_at, claimed_at, completed_at, result "
            "FROM execution_bridge_commands WHERE device_id = ? ORDER BY created_at DESC LIMIT ?",
            (device_id, limit),
        ).fetchall()
    return [
        {**dict(row), "result": json.loads(row["result"]) if row["result"] else None}
        for row in rows
    ]


def revoke_device(store: Any, device_id: str) -> bool:
    now = _iso()
    store.initialize()
    with store.session() as db:
        cursor = db.execute(
            "UPDATE execution_bridge_devices SET status = 'revoked', revoked_at = ? WHERE id = ? AND status = 'active'",
            (now, device_id),
        )
        if cursor.rowcount:
            db.execute(
                "UPDATE execution_bridge_commands SET status = 'canceled', completed_at = ? "
                "WHERE device_id = ? AND status IN ('queued', 'claimed')",
                (now, device_id),
            )
    if cursor.rowcount:
        _audit(store, "execution_bridge_device_revoked", device_id)
    return cursor.rowcount > 0


def _audit(store: Any, event: str, device_id: str | None) -> None:
    now = _iso()
    details = json.dumps({"device_id": device_id, "token_logged": False, "broker_credentials_used": False},
                         separators=(",", ":"))
    store.initialize()
    with store.session() as db:
        db.execute(
            "INSERT INTO audit_log(event, resource, record_id, occurred_at, details) VALUES (?, ?, ?, ?, ?)",
            (event, "execution_bridge", device_id, now, details),
        )
