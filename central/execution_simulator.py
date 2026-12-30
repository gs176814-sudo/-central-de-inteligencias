"""Fail-closed dry-run simulator; this module never submits broker orders."""
from __future__ import annotations
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
from typing import Any

_REQUIRED_PREFLIGHT_GATES = (
    "market_open", "quote_fresh", "spread_within_limit", "depth_sufficient",
    "balance_verified", "broker_filters_valid", "risk_limits_ok",
    "no_conflicting_order",
)

def payload_digest(payload: dict[str, Any]) -> str:
    """Return a stable SHA-256 digest for a JSON-compatible immutable payload."""
    if not isinstance(payload, dict) or not payload:
        raise ValueError("Payload deve ser um objeto não vazio.")
    try:
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                               ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError("Payload deve conter somente valores JSON finitos.") from exc
    return sha256(canonical.encode("utf-8")).hexdigest()

def _parse_timestamp(value: Any, label: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} é obrigatório.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{label} deve ser ISO 8601.") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{label} deve conter fuso horário.")
    return parsed.astimezone(timezone.utc)

class ExecutionSimulator:
    """Evaluate an approved payload without network or broker integration."""
    def __init__(self, *, execution_enabled: bool = False) -> None:
        if execution_enabled is not False:
            raise ValueError("Execução real não pode ser habilitada no simulador.")
        self.execution_enabled = False
        self._results: dict[str, dict[str, Any]] = {}
        self._audit: list[dict[str, Any]] = []

    def simulate(self, payload: dict[str, Any], approval: dict[str, Any] | None,
                 preflight: dict[str, Any] | None, idempotency_key: str, *,
                 now: str | None = None) -> dict[str, Any]:
        if not isinstance(idempotency_key, str) or not idempotency_key.strip() or len(idempotency_key) > 128:
            raise ValueError("Chave idempotente inválida.")
        digest = payload_digest(payload)
        prior = self._results.get(idempotency_key)
        if prior is not None:
            if prior["payload_hash"] == digest:
                return deepcopy(prior)
            return self._result("rejected", "idempotency_conflict", digest, idempotency_key)
        current_time = _parse_timestamp(now or datetime.now(timezone.utc).isoformat(), "Horário atual")
        reasons: list[str] = []
        if not isinstance(approval, dict) or approval.get("approved") is not True:
            reasons.append("Aprovação explícita ausente.")
        else:
            if approval.get("payload_hash") != digest:
                reasons.append("Hash da aprovação não corresponde ao payload.")
            if not isinstance(approval.get("approval_id"), str) or not approval["approval_id"].strip():
                reasons.append("Identificador da aprovação ausente.")
            try:
                approved_at = _parse_timestamp(approval.get("approved_at"), "Horário da aprovação")
                expires_at = _parse_timestamp(approval.get("expires_at"), "Validade da aprovação")
                if approved_at > current_time:
                    reasons.append("Aprovação ainda não estava válida no horário informado.")
                if expires_at <= current_time:
                    reasons.append("Aprovação expirada.")
                if expires_at <= approved_at:
                    reasons.append("Janela de aprovação inválida.")
            except ValueError as exc:
                reasons.append(str(exc))
        if not isinstance(preflight, dict):
            reasons.append("Evidências de pré-checagem ausentes.")
        else:
            for gate in _REQUIRED_PREFLIGHT_GATES:
                if preflight.get(gate) is not True:
                    reasons.append(f"Gate de pré-checagem não aprovado: {gate}.")
        state = "dry_run_ready" if not reasons else "rejected"
        result = self._result(state, "all_dry_run_gates_passed" if not reasons else "preflight_rejected",
                              digest, idempotency_key, reasons)
        self._results[idempotency_key] = deepcopy(result)
        self._audit.append({
            "event": "dry_run_evaluated", "idempotency_key": idempotency_key,
            "payload_hash": digest, "state": state, "reason_count": len(reasons),
            "occurred_at": current_time.isoformat(),
        })
        return deepcopy(result)

    def audit_events(self) -> list[dict[str, Any]]:
        return deepcopy(self._audit)

    @staticmethod
    def _result(state: str, reason_code: str, digest: str, key: str,
                reasons: list[str] | None = None) -> dict[str, Any]:
        return {
            "state": state, "reason_code": reason_code, "reasons": list(reasons or []),
            "idempotency_key": key, "payload_hash": digest, "execution_mode": "dry_run",
            "execution_enabled": False, "broker_request_sent": False,
            "live_execution_available": False,
        }
