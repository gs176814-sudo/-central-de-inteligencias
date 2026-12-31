"""Secure, durable browser-control queue for the Central Chrome extension.

The extension receives only typed, expiring commands. It never receives the CEO
session token and cannot request arbitrary JavaScript execution.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import ipaddress
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field

RESOURCE = "tasks"  # Existing durable PostgreSQL/SQLite record store.
MAX_COMMAND_TTL_SECONDS = 120
LEASE_SECONDS = 30
MAX_RESULT_CHARS = 5000
ACTIONS = {"inspect", "click", "type", "navigate"}
SENSITIVE = (
    "password", "passwd", "senha", "token", "secret", "card", "cartao",
    "cvv", "bank", "banco", "payment", "pagamento", "withdraw", "saque",
    "transfer", "order", "ordem", "buy", "sell", "trade", "negoci",
    "checkout", "wallet", "carteira", "pix", "deposit", "withdrawal",
)
SENSITIVE_HOSTS = (
    "binance", "coinbase", "kraken", "bybit", "okx", "metatrader",
    "iqoption", "quotex", "broker", "exchange", "bank", "banco",
    "paypal", "stripe", "mercadopago",
)


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat()


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _public_https_origin(value: str) -> str:
    try:
        parsed = urlsplit(value.strip())
        host = (parsed.hostname or "").lower().rstrip(".")
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Origem HTTPS inválida.") from exc
    if (parsed.scheme != "https" or not host or parsed.username or parsed.password
            or parsed.path not in ("", "/") or parsed.query or parsed.fragment):
        raise ValueError("Origem precisa ser uma URL HTTPS pública.")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        if host == "localhost" or "." not in host or host.startswith("."):
            raise ValueError("Origem local ou privada não é permitida.")
    else:
        if not address.is_global:
            raise ValueError("Endereços IP privados não são permitidos.")
    if port is not None and not 1 <= port <= 65535:
        raise ValueError("Porta inválida.")
    if any(term in host for term in SENSITIVE_HOSTS):
        raise ValueError("Domínio financeiro ou de corretora bloqueado.")
    return f"https://{host}" + (f":{port}" if port and port != 443 else "")

def _find(store, kind: str, *, record_id: str | None = None) -> dict | None:
    for item in store.list_records(RESOURCE, limit=500):
        if item.get("kind") == kind and (record_id is None or item.get("id") == record_id):
            return item
    return None


def _devices(store, include_revoked: bool = False) -> list[dict]:
    return [
        item for item in store.list_records(RESOURCE, limit=500)
        if item.get("kind") == "browser_device"
        and (include_revoked or item.get("status") == "active")
    ]


def _device_auth(store, authorization: str | None) -> dict:
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or len(token) < 32:
        raise HTTPException(401, "Credencial do dispositivo ausente.")
    token_hash = digest(token)
    for device in _devices(store):
        if hmac.compare_digest(device.get("token_hash", ""), token_hash):
            return device
    raise HTTPException(401, "Dispositivo revogado ou credencial inválida.")


def _complete_pairing_atomically(store, pairing_id: str, code_hash: str,
                                  label: str, token: str) -> dict:
    """Consume the one-time pairing code and create the device in one DB transaction."""
    store.initialize()
    now = iso(now_utc())
    device_id = str(uuid.uuid4())
    with store.session() as db:
        row = db.execute(
            "SELECT data FROM records WHERE id = ? AND resource = ?",
            (pairing_id, RESOURCE),
        ).fetchone()
        if not row:
            raise HTTPException(401, "Código inválido ou já utilizado.")
        pairing = json.loads(row["data"])
        if (pairing.get("kind") != "browser_pairing"
                or pairing.get("status") != "pending"
                or not hmac.compare_digest(pairing.get("code_hash", ""), code_hash)):
            raise HTTPException(401, "Código inválido ou já utilizado.")
        if datetime.fromisoformat(pairing["expires_at"]) <= now_utc():
            raise HTTPException(410, "Código de pareamento expirado.")
        device = {
            "kind": "browser_device", "label": label,
            "token_hash": digest(token), "allowed_origins": pairing["allowed_origins"],
            "status": "active", "last_seen_at": now, "paired_at": now,
        }
        updated_pairing = {
            **pairing, "status": "paired", "device_id": device_id,
            "code_hash": "", "paired_at": now,
        }
        db.execute(
            "INSERT INTO records(id, resource, data, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (device_id, RESOURCE, json.dumps(device, ensure_ascii=False, separators=(",", ":")), now, now),
        )
        cursor = db.execute(
            "UPDATE records SET data = ?, updated_at = ? "
            "WHERE id = ? AND resource = ? AND data = ?",
            (json.dumps(updated_pairing, ensure_ascii=False, separators=(",", ":")),
             now, pairing_id, RESOURCE, row["data"]),
        )
        if cursor.rowcount != 1:
            raise HTTPException(409, "Código já consumido por outro pareamento.")
        db.execute("UPDATE snapshot_meta SET revision = revision + 2 WHERE id = 1")
        db.execute(
            "INSERT INTO audit_log(event, resource, record_id, occurred_at, details) "
            "VALUES (?, ?, ?, ?, ?)",
            ("browser_device_paired", RESOURCE, device_id, now,
             json.dumps({"label": label, "allowed_origins": device["allowed_origins"]})),
        )
        db.execute(
            "INSERT INTO audit_log(event, resource, record_id, occurred_at, details) "
            "VALUES (?, ?, ?, ?, ?)",
            ("browser_pairing_consumed", RESOURCE, pairing_id, now,
             json.dumps({"device_id": device_id})),
        )
    return {**device, "id": device_id}


def _create_command_idempotent(store, data: dict) -> tuple[dict, bool]:
    """Persist one command per device/idempotency key, rejecting key reuse with changed payload."""
    store.initialize()
    record_id = digest("central-browser-command:" + data["device_id"] + ":" + data["idempotency_key"])
    now = iso(now_utc())
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    try:
        with store.session() as db:
            existing = db.execute(
                "SELECT data, created_at, updated_at FROM records WHERE id = ? AND resource = ?",
                (record_id, RESOURCE),
            ).fetchone()
            if existing:
                saved = json.loads(existing["data"])
                fields = ("action", "origin", "selector", "value", "url", "ttl_seconds")
                if any(saved.get(field) != data.get(field) for field in fields):
                    raise HTTPException(409, "Chave idempotente reutilizada com conteúdo diferente.")
                return ({**saved, "id": record_id, "created_at": existing["created_at"],
                         "updated_at": existing["updated_at"]}, True)
            db.execute(
                "INSERT INTO records(id, resource, data, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (record_id, RESOURCE, encoded, now, now),
            )
            db.execute("UPDATE snapshot_meta SET revision = revision + 1 WHERE id = 1")
            db.execute(
                "INSERT INTO audit_log(event, resource, record_id, occurred_at, details) VALUES (?, ?, ?, ?, ?)",
                ("browser_command_queued", RESOURCE, record_id, now,
                 json.dumps({"device_id": data["device_id"], "action": data["action"], "origin": data["origin"]})),
            )
        return ({**data, "id": record_id, "created_at": now, "updated_at": now}, False)
    except HTTPException:
        raise
    except Exception:
        # A concurrent request may have inserted the deterministic primary key first.
        existing = next((x for x in store.list_records(RESOURCE, limit=500)
                         if x.get("id") == record_id and x.get("kind") == "browser_command"), None)
        if existing:
            fields = ("action", "origin", "selector", "value", "url", "ttl_seconds")
            if any(existing.get(field) != data.get(field) for field in fields):
                raise HTTPException(409, "Chave idempotente reutilizada com conteúdo diferente.")
            return existing, True
        raise


def _claim_command_atomically(store, command_id: str, device_id: str) -> dict | None:
    """Acquire a short lease with compare-and-swap; stale workers cannot post results."""
    store.initialize()
    now_dt = now_utc()
    now = iso(now_dt)
    lease_token = secrets.token_urlsafe(24)
    with store.session() as db:
        row = db.execute(
            "SELECT data FROM records WHERE id = ? AND resource = ?",
            (command_id, RESOURCE),
        ).fetchone()
        if not row:
            return None
        command = json.loads(row["data"])
        if command.get("kind") != "browser_command" or command.get("device_id") != device_id:
            return None
        if command.get("status") not in {"queued", "leased"}:
            return None
        if datetime.fromisoformat(command["expires_at"]) <= now_dt:
            updated = {**command, "status": "expired", "lease_token_hash": ""}
            db.execute(
                "UPDATE records SET data = ?, updated_at = ? WHERE id = ? AND resource = ? AND data = ?",
                (json.dumps(updated, ensure_ascii=False, separators=(",", ":")),
                 now, command_id, RESOURCE, row["data"]),
            )
            db.execute("UPDATE snapshot_meta SET revision = revision + 1 WHERE id = 1")
            db.execute(
                "INSERT INTO audit_log(event, resource, record_id, occurred_at, details) VALUES (?, ?, ?, ?, ?)",
                ("browser_command_expired", RESOURCE, command_id, now, "{}"),
            )
            return None
        lease_until = command.get("lease_expires_at")
        if command.get("status") == "leased" and lease_until:
            if datetime.fromisoformat(lease_until) > now_dt:
                return None
        updated = {
            **command, "status": "leased",
            "lease_expires_at": iso(now_dt + timedelta(seconds=LEASE_SECONDS)),
            "lease_token_hash": digest(lease_token),
        }
        cursor = db.execute(
            "UPDATE records SET data = ?, updated_at = ? WHERE id = ? AND resource = ? AND data = ?",
            (json.dumps(updated, ensure_ascii=False, separators=(",", ":")),
             now, command_id, RESOURCE, row["data"]),
        )
        if cursor.rowcount != 1:
            return None
        db.execute("UPDATE snapshot_meta SET revision = revision + 1 WHERE id = 1")
        db.execute(
            "INSERT INTO audit_log(event, resource, record_id, occurred_at, details) VALUES (?, ?, ?, ?, ?)",
            ("browser_command_leased", RESOURCE, command_id, now,
             json.dumps({"device_id": device_id})),
        )
    claimed = {**updated, "id": command_id, "lease_token": lease_token}
    claimed.pop("lease_token_hash", None)
    return claimed


class PairingStart(BaseModel):
    device_label: str = Field(default="Chrome do CEO", min_length=2, max_length=80)
    allowed_origins: list[str] = Field(min_length=1, max_length=20)


class PairingComplete(BaseModel):
    code: str = Field(min_length=8, max_length=20, pattern=r"^[A-Z0-9-]+$")
    device_label: str = Field(default="Chrome", min_length=2, max_length=80)


class CommandCreate(BaseModel):
    device_id: str = Field(min_length=20, max_length=64)
    action: str
    origin: str = Field(min_length=10, max_length=300)
    selector: str = Field(default="", max_length=300)
    value: str = Field(default="", max_length=2000)
    url: str = Field(default="", max_length=2000)
    idempotency_key: str = Field(min_length=16, max_length=100)
    ttl_seconds: int = Field(default=60, ge=10, le=MAX_COMMAND_TTL_SECONDS)


class CommandResult(BaseModel):
    command_id: str = Field(min_length=20, max_length=64)
    lease_token: str = Field(min_length=24, max_length=100)
    status: str = Field(pattern=r"^(completed|failed)$")
    result: dict = Field(default_factory=dict)


def build_router(configured_store, require_ceo) -> APIRouter:
    router = APIRouter()

    @router.post("/api/browser/pairing/start")
    def start_pairing(body: PairingStart, _: str = Depends(require_ceo)):
        store = configured_store()
        try:
            origins = sorted({_public_https_origin(origin) for origin in body.allowed_origins})
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        code = secrets.token_urlsafe(9).replace("_", "A").replace("-", "B").upper()
        record = store.create_record(RESOURCE, {
            "kind": "browser_pairing", "code_hash": digest(code),
            "device_label": body.device_label, "allowed_origins": origins,
            "status": "pending", "attempts": 0,
            "expires_at": iso(now_utc() + timedelta(minutes=5)),
        })
        return {"pairing_id": record["id"], "code": code, "expires_in_seconds": 300,
                "allowed_origins": origins}

    @router.post("/api/browser/pair")
    def complete_pairing(body: PairingComplete):
        store = configured_store()
        candidate = digest(body.code)
        pairing = next((x for x in store.list_records(RESOURCE, limit=500)
                        if x.get("kind") == "browser_pairing"
                        and x.get("status") == "pending"
                        and hmac.compare_digest(x.get("code_hash", ""), candidate)), None)
        if not pairing:
            raise HTTPException(401, "Código inválido, expirado ou já utilizado.")
        if datetime.fromisoformat(pairing["expires_at"]) <= now_utc():
            store.update_record(RESOURCE, pairing["id"], {**pairing, "status": "expired"})
            raise HTTPException(410, "Código de pareamento expirado.")
        token = secrets.token_urlsafe(48)
        device = _complete_pairing_atomically(
            store, pairing["id"], candidate, body.device_label, token
        )
        return {"device_id": device["id"], "device_token": token,
                "allowed_origins": device["allowed_origins"],
                "poll_interval_seconds": 30}

    @router.get("/api/browser/devices")
    def list_devices(_: str = Depends(require_ceo)):
        store = configured_store()
        return {"items": [{
            "id": x["id"], "label": x["label"], "status": x["status"],
            "allowed_origins": x["allowed_origins"],
            "paired_at": x.get("paired_at"), "last_seen_at": x.get("last_seen_at"),
        } for x in _devices(store, include_revoked=True)]}

    @router.post("/api/browser/devices/{device_id}/revoke")
    def revoke_device(device_id: str, _: str = Depends(require_ceo)):
        store = configured_store()
        device = _find(store, "browser_device", record_id=device_id)
        if not device:
            raise HTTPException(404, "Dispositivo não encontrado.")
        store.update_record(RESOURCE, device_id, {**device, "status": "revoked",
                                                   "revoked_at": iso(now_utc()), "token_hash": ""})
        for command in store.list_records(RESOURCE, limit=500):
            if (command.get("kind") == "browser_command"
                    and command.get("device_id") == device_id
                    and command.get("status") in {"queued", "leased"}):
                store.update_record(RESOURCE, command["id"], {
                    **command, "status": "cancelled", "lease_token_hash": "",
                    "lease_expires_at": None, "cancelled_at": iso(now_utc()),
                })
        return {"status": "revoked", "device_id": device_id}

    @router.post("/api/browser/commands")
    def create_command(body: CommandCreate, _: str = Depends(require_ceo)):
        store = configured_store()
        device = _find(store, "browser_device", record_id=body.device_id)
        if not device or device.get("status") != "active":
            raise HTTPException(404, "Dispositivo ativo não encontrado.")
        if body.action not in ACTIONS:
            raise HTTPException(422, "Ação não permitida.")
        try:
            origin = _public_https_origin(body.origin)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        if origin not in device.get("allowed_origins", []):
            raise HTTPException(403, "Origem não autorizada para este dispositivo.")
        if body.action in {"click", "type"} and not body.selector.strip():
            raise HTTPException(422, "Seletor CSS obrigatório.")
        if body.action == "type" and not body.value:
            raise HTTPException(422, "Texto vazio.")
        if body.action == "navigate":
            try:
                target = urlsplit(body.url)
                target_origin = _public_https_origin(f"{target.scheme}://{target.netloc}")
            except ValueError as exc:
                raise HTTPException(422, "URL de navegação inválida.") from exc
            if target_origin != origin:
                raise HTTPException(403, "Navegação limitada à origem autorizada.")
        if any(term in (body.selector + " " + body.value + " " + body.url).lower()
               for term in SENSITIVE):
            raise HTTPException(403, "Comando bloqueado por política de segurança.")
        created = now_utc()
        command_data = {
            "kind": "browser_command", "device_id": body.device_id,
            "action": body.action, "origin": origin, "selector": body.selector,
            "value": body.value, "url": body.url, "ttl_seconds": body.ttl_seconds,
            "idempotency_key": body.idempotency_key, "status": "queued",
            "created_at_utc": iso(created),
            "expires_at": iso(created + timedelta(seconds=body.ttl_seconds)),
            "lease_expires_at": None, "lease_token_hash": "", "result": None,
        }
        command, duplicate = _create_command_idempotent(store, command_data)
        return {"command": command, "duplicate": duplicate}

    @router.get("/api/browser/commands")
    def list_commands(device_id: str, limit: int = 50, _: str = Depends(require_ceo)):
        if not 1 <= limit <= 100:
            raise HTTPException(422, "Limite inválido.")
        store = configured_store()
        items = [x for x in store.list_records(RESOURCE, limit=500)
                 if x.get("kind") == "browser_command" and x.get("device_id") == device_id]
        items.sort(key=lambda x: x.get("created_at_utc", ""), reverse=True)
        return {"items": [{k: v for k, v in item.items() if k != "lease_token_hash"}
                         for item in items[:limit]]}

    @router.get("/api/browser/device/next")
    def next_command(authorization: str | None = Header(default=None)):
        store = configured_store()
        device = _device_auth(store, authorization)
        now = now_utc()
        store.update_record(RESOURCE, device["id"], {**device, "last_seen_at": iso(now)})
        commands = [x for x in store.list_records(RESOURCE, limit=500)
                    if x.get("kind") == "browser_command"
                    and x.get("device_id") == device["id"]
                    and x.get("status") in {"queued", "leased"}]
        commands.sort(key=lambda x: x.get("created_at_utc", ""))
        for command in commands:
            if datetime.fromisoformat(command["expires_at"]) <= now:
                _claim_command_atomically(store, command["id"], device["id"])
                continue
            claimed = _claim_command_atomically(store, command["id"], device["id"])
            if claimed:
                return {"command": claimed, "lease_seconds": LEASE_SECONDS}
            # Preserve strict FIFO: do not lease a later command while the oldest
            # unexpired command is still leased or being claimed by another poll.
            return {"command": None, "retry_after_seconds": 3}
        return {"command": None, "retry_after_seconds": 5}

    @router.post("/api/browser/device/result")
    def submit_result(body: CommandResult, authorization: str | None = Header(default=None)):
        store = configured_store()
        device = _device_auth(store, authorization)
        command = _find(store, "browser_command", record_id=body.command_id)
        if not command or command.get("device_id") != device["id"]:
            raise HTTPException(404, "Comando não encontrado para este dispositivo.")
        lease_expires = command.get("lease_expires_at")
        if (command.get("status") != "leased" or not lease_expires
                or datetime.fromisoformat(lease_expires) <= now_utc()
                or not hmac.compare_digest(command.get("lease_token_hash", ""), digest(body.lease_token))):
            raise HTTPException(409, "Reserva inválida, expirada ou já finalizada.")
        if datetime.fromisoformat(command["expires_at"]) <= now_utc():
            store.update_record(RESOURCE, command["id"], {**command, "status": "expired"})
            raise HTTPException(410, "Comando expirado.")
        safe_result = {k: v for k, v in body.result.items()
                       if k in {"ok", "title", "url", "text", "message", "error", "action", "finished_at"}}
        encoded = str(safe_result)
        if len(encoded) > MAX_RESULT_CHARS:
            raise HTTPException(413, "Resultado acima do limite permitido.")
        updated = {**command, "status": body.status, "result": safe_result,
                   "finished_at": iso(now_utc()), "lease_expires_at": None, "lease_token_hash": ""}
        store.update_record(RESOURCE, command["id"], updated)
        return {"status": body.status, "command_id": command["id"]}

    return router
