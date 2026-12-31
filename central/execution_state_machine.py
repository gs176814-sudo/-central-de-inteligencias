"""Local-only execution state machine and deterministic gateway simulator.

This module has no network client, broker adapter, credentials, or live-order path.
"""
from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import json
from threading import RLock
from typing import Any


class StateTransitionError(ValueError):
    """Raised when an event is not valid for the current order state."""


class ExecutionStateMachine:
    """In-memory state machine for simulated orders; live execution is impossible."""

    TERMINAL_STATES = frozenset({"rejected", "expired", "invalidated", "canceled", "filled"})
    RECONCILABLE_STATES = frozenset({"unknown", "reconciliation_required"})

    def __init__(self, *, execution_enabled: bool = False, store: Any | None = None,
                 state_key: str = "execution_state_machine:default") -> None:
        if execution_enabled is not False:
            raise ValueError("Execução real não pode ser habilitada.")
        if not isinstance(state_key, str) or not state_key.strip() or len(state_key) > 160:
            raise ValueError("Chave de persistência inválida.")
        self.execution_enabled = False
        self._store = store
        self._state_key = state_key
        self._lock = RLock()
        self._orders: dict[str, dict[str, Any]] = {}
        self._audit: list[dict[str, Any]] = []
        self._event_ids: set[tuple[str, str]] = set()
        if self._store is not None:
            if not callable(getattr(self._store, "initialize", None)) or not callable(getattr(self._store, "session", None)):
                raise TypeError("Store deve oferecer initialize() e session().")
            self._store.initialize()

    def _snapshot(self) -> dict[str, Any]:
        return {
            "version": 1,
            "orders": deepcopy(self._orders),
            "audit": deepcopy(self._audit),
            "event_ids": [list(item) for item in sorted(self._event_ids)],
        }

    def _restore(self, snapshot: Any) -> None:
        if (
            not isinstance(snapshot, dict) or snapshot.get("version") != 1
            or not isinstance(snapshot.get("orders"), dict)
            or not isinstance(snapshot.get("audit"), list)
            or not isinstance(snapshot.get("event_ids"), list)
        ):
            raise RuntimeError("Ledger de execução inválido; operação bloqueada.")
        event_ids: set[tuple[str, str]] = set()
        for item in snapshot["event_ids"]:
            if not isinstance(item, list) or len(item) != 2 or not all(isinstance(x, str) for x in item):
                raise RuntimeError("Índice de eventos do ledger inválido; operação bloqueada.")
            event_ids.add((item[0], item[1]))
        self._orders = deepcopy(snapshot["orders"])
        self._audit = deepcopy(snapshot["audit"])
        self._event_ids = event_ids

    @contextmanager
    def _state_transaction(self, *, persist: bool = True):
        with self._lock:
            before = self._snapshot()
            if self._store is None:
                try:
                    yield
                except Exception:
                    self._restore(before)
                    raise
                return
            try:
                with self._store.session() as db:
                    if getattr(self._store, "is_postgres", False):
                        db.execute("SELECT pg_advisory_xact_lock(1279876544, 20261231)")
                    else:
                        db.execute("BEGIN IMMEDIATE")
                    row = db.execute(
                        "SELECT data FROM runtime_state WHERE state_key = ?", (self._state_key,)
                    ).fetchone()
                    if row is None:
                        self._restore({"version": 1, "orders": {}, "audit": [], "event_ids": []})
                    else:
                        try:
                            loaded = json.loads(row["data"])
                        except (TypeError, ValueError, KeyError) as exc:
                            raise RuntimeError("Ledger de execução corrompido; operação bloqueada.") from exc
                        self._restore(loaded)
                    before = self._snapshot()
                    yield
                    if persist:
                        encoded = json.dumps(
                            self._snapshot(), sort_keys=True, separators=(",", ":"),
                            ensure_ascii=False, allow_nan=False,
                        )
                        db.execute(
                            "INSERT INTO runtime_state(state_key, data, updated_at) VALUES (?, ?, ?) "
                            "ON CONFLICT(state_key) DO UPDATE SET data = excluded.data, updated_at = excluded.updated_at",
                            (self._state_key, encoded, datetime.now(timezone.utc).isoformat()),
                        )
            except Exception:
                self._restore(before)
                raise

    @staticmethod
    def _positive_decimal(value: Any, label: str) -> Decimal:
        try:
            parsed = Decimal(str(value))
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise ValueError(f"{label} inválida.") from exc
        if not parsed.is_finite() or parsed <= 0:
            raise ValueError(f"{label} deve ser positiva e finita.")
        return parsed

    @staticmethod
    def _format(value: Decimal) -> str:
        return format(value.normalize(), "f")

    def create(self, client_order_id: str, payload_hash: str, quantity: Any) -> dict[str, Any]:
        with self._state_transaction():
            return self._create(client_order_id, payload_hash, quantity)

    def _create(self, client_order_id: str, payload_hash: str, quantity: Any) -> dict[str, Any]:
        if not isinstance(client_order_id, str) or not client_order_id.strip() or len(client_order_id) > 128:
            raise ValueError("client_order_id inválido.")
        if client_order_id in self._orders:
            existing = self._orders[client_order_id]
            if existing["payload_hash"] == payload_hash and existing["quantity"] == self._format(self._positive_decimal(quantity, "Quantidade")):
                return deepcopy(existing)
            raise StateTransitionError("Conflito de idempotência: ID já usado com dados diferentes.")
        if not isinstance(payload_hash, str) or len(payload_hash) != 64 or any(c not in "0123456789abcdef" for c in payload_hash):
            raise ValueError("Hash SHA-256 inválido.")
        total = self._positive_decimal(quantity, "Quantidade")
        order = {
            "client_order_id": client_order_id,
            "payload_hash": payload_hash,
            "state": "draft",
            "quantity": self._format(total),
            "filled_quantity": "0",
            "remaining_quantity": self._format(total),
            "average_fill_price": None,
            "external_order_id": None,
            "reason": None,
        }
        self._orders[client_order_id] = order
        self._record(client_order_id, "created", {"state": "draft"})
        return deepcopy(order)

    def apply(self, client_order_id: str, event: str, *, event_id: str | None = None,
              **data: Any) -> dict[str, Any]:
        with self._state_transaction():
            return self._apply(client_order_id, event, event_id=event_id, **data)

    def _apply(self, client_order_id: str, event: str, *, event_id: str | None = None,
               **data: Any) -> dict[str, Any]:
        order = self._get(client_order_id)
        if event_id is not None:
            if not isinstance(event_id, str) or not event_id.strip():
                raise ValueError("event_id inválido.")
            event_key = (client_order_id, event_id)
            if event_key in self._event_ids:
                return deepcopy(order)
        state = order["state"]
        if state in self.TERMINAL_STATES:
            raise StateTransitionError(f"Estado terminal não aceita evento: {state}.")

        if event == "approve" and state == "draft":
            order["state"] = "approved"
        elif event == "preflight_passed" and state == "approved":
            order["state"] = "preflight_passed"
        elif event == "submit" and state == "preflight_passed":
            order["state"] = "submitted"
        elif event == "acknowledge" and state == "submitted":
            external_id = data.get("external_order_id")
            if not isinstance(external_id, str) or not external_id.strip():
                raise ValueError("ID externo simulado obrigatório no acknowledge.")
            order["external_order_id"] = external_id
            order["state"] = "acknowledged"
        elif event == "timeout_before_submit" and state == "preflight_passed":
            order["state"] = "rejected"
            order["reason"] = "timeout_before_submission"
        elif event == "timeout_after_submit" and state in {"submitted", "acknowledged", "partially_filled", "cancel_requested"}:
            order["state"] = "unknown"
            order["reason"] = "submission_outcome_unknown"
        elif event == "fill" and state in {"acknowledged", "partially_filled", "cancel_requested"}:
            self._apply_fill(order, data)
        elif event == "cancel_request" and state in {"acknowledged", "partially_filled"}:
            order["state"] = "cancel_requested"
        elif event == "cancel_confirmed" and state == "cancel_requested":
            order["state"] = "canceled"
        elif event == "cancel_rejected" and state == "cancel_requested":
            order["state"] = "partially_filled" if Decimal(order["filled_quantity"]) > 0 else "acknowledged"
        elif event == "reconcile" and state in self.RECONCILABLE_STATES:
            self._apply_reconciliation(order, data)
        elif event == "reconcile_mismatch" and state in {
            "submitted", "acknowledged", "partially_filled", "cancel_requested",
            "unknown", "reconciliation_required",
        }:
            order["state"] = "reconciliation_required"
            order["reason"] = "local_remote_state_mismatch"
        else:
            raise StateTransitionError(f"Evento '{event}' não permitido no estado '{state}'.")

        if event_id is not None:
            self._event_ids.add((client_order_id, event_id))
        self._record(client_order_id, event, {"state": order["state"], "event_id": event_id})
        return deepcopy(order)

    def _apply_fill(self, order: dict[str, Any], data: dict[str, Any]) -> None:
        amount = self._positive_decimal(data.get("quantity"), "Quantidade executada")
        price = self._positive_decimal(data.get("price"), "Preço médio")
        was_cancel_requested = order["state"] == "cancel_requested"
        filled = Decimal(order["filled_quantity"]) + amount
        total = Decimal(order["quantity"])
        if filled > total:
            raise StateTransitionError("Execução acumulada excede a quantidade aprovada.")
        previous_notional = Decimal(order["average_fill_price"] or "0") * Decimal(order["filled_quantity"])
        average = (previous_notional + price * amount) / filled
        order["filled_quantity"] = self._format(filled)
        order["remaining_quantity"] = self._format(total - filled)
        order["average_fill_price"] = self._format(average)
        order["state"] = "filled" if filled == total else ("cancel_requested" if was_cancel_requested else "partially_filled")

    def _apply_reconciliation(self, order: dict[str, Any], data: dict[str, Any]) -> None:
        status = data.get("status")
        if status == "not_found":
            order["state"] = "reconciliation_required"
            order["reason"] = "no_remote_evidence"
            return
        if status not in {"acknowledged", "partially_filled", "filled", "canceled"}:
            raise ValueError("Status de reconciliação inválido.")
        if status in {"partially_filled", "filled"}:
            filled = self._positive_decimal(data.get("filled_quantity"), "Quantidade reconciliada")
            total = Decimal(order["quantity"])
            if filled > total or (status == "filled" and filled != total) or (status == "partially_filled" and filled >= total):
                raise ValueError("Quantidade reconciliada incompatível com o status.")
            if filled < Decimal(order["filled_quantity"]):
                raise ValueError("Reconciliação não pode reduzir quantidade já confirmada localmente.")
            average_price = self._positive_decimal(data.get("average_fill_price"), "Preço médio reconciliado")
            order["filled_quantity"] = self._format(filled)
            order["remaining_quantity"] = self._format(total - filled)
            order["average_fill_price"] = self._format(average_price)
        elif status == "acknowledged" and Decimal(order["filled_quantity"]) > 0:
            raise ValueError("Reconciliação não pode apagar fills locais.")
        order["state"] = status
        order["reason"] = None

    def get(self, client_order_id: str) -> dict[str, Any]:
        with self._state_transaction(persist=False):
            return deepcopy(self._get(client_order_id))

    def all_orders(self) -> list[dict[str, Any]]:
        with self._state_transaction(persist=False):
            return [deepcopy(item) for item in self._orders.values()]

    def audit_events(self) -> list[dict[str, Any]]:
        with self._state_transaction(persist=False):
            return deepcopy(self._audit)

    def _get(self, client_order_id: str) -> dict[str, Any]:
        try:
            return self._orders[client_order_id]
        except KeyError as exc:
            raise KeyError("Ordem simulada não encontrada.") from exc

    def _record(self, client_order_id: str, event: str, details: dict[str, Any]) -> None:
        self._audit.append({
            "client_order_id": client_order_id, "event": event,
            "occurred_at": datetime.now(timezone.utc).isoformat(), **details,
        })

class SimulatedExecutionGateway:
    """Deterministic gateway facade; it never sends a request outside this process."""

    def __init__(self, *, execution_enabled: bool = False, store: Any | None = None,
                 state_key: str = "execution_state_machine:default") -> None:
        if execution_enabled is not False:
            raise ValueError("Gateway simulado não permite execução real.")
        self.execution_enabled = False
        self.state_machine = ExecutionStateMachine(
            execution_enabled=False, store=store, state_key=state_key
        )

    def submit(self, *, client_order_id: str, payload_hash: str, quantity: Any,
               dry_run_result: dict[str, Any],
               kill_switch_active: bool | None) -> dict[str, Any]:
        if kill_switch_active is not False:
            raise StateTransitionError("Gateway bloqueado: kill switch ativo ou indisponível.")
        if (
            not isinstance(dry_run_result, dict)
            or dry_run_result.get("state") != "dry_run_ready"
            or dry_run_result.get("execution_mode") != "dry_run"
            or dry_run_result.get("payload_hash") != payload_hash
            or dry_run_result.get("execution_enabled") is not False
            or dry_run_result.get("broker_request_sent") is not False
            or dry_run_result.get("live_execution_available") is not False
        ):
            raise StateTransitionError("Gateway bloqueado: resultado dry-run ausente, inválido ou divergente.")
        with self.state_machine._state_transaction():
            existing = self.state_machine._orders.get(client_order_id)
            if existing is not None:
                expected_quantity = self.state_machine._format(
                    self.state_machine._positive_decimal(quantity, "Quantidade")
                )
                if existing["payload_hash"] != payload_hash or existing["quantity"] != expected_quantity:
                    raise StateTransitionError("Conflito de idempotência: ID já usado com dados diferentes.")
                return deepcopy(existing)
            self.state_machine._create(client_order_id, payload_hash, quantity)
            for event in ("approve", "preflight_passed", "submit"):
                self.state_machine._apply(client_order_id, event)
            return self.state_machine._apply(
                client_order_id, "acknowledge", external_order_id=f"sim-{client_order_id}"
            )

    def timeout(self, client_order_id: str, *, before_submit: bool = False) -> dict[str, Any]:
        event = "timeout_before_submit" if before_submit else "timeout_after_submit"
        return self.state_machine.apply(client_order_id, event)

    def fill(self, client_order_id: str, *, quantity: Any, price: Any,
             event_id: str) -> dict[str, Any]:
        return self.state_machine.apply(
            client_order_id, "fill", quantity=quantity, price=price, event_id=event_id
        )

    def cancel(self, client_order_id: str) -> dict[str, Any]:
        return self.state_machine.apply(client_order_id, "cancel_request")

    def confirm_cancel(self, client_order_id: str, *, accepted: bool) -> dict[str, Any]:
        event = "cancel_confirmed" if accepted else "cancel_rejected"
        return self.state_machine.apply(client_order_id, event)

    def reconcile(self, client_order_id: str, *, status: str,
                  filled_quantity: Any | None = None) -> dict[str, Any]:
        data: dict[str, Any] = {"status": status}
        if filled_quantity is not None:
            data["filled_quantity"] = filled_quantity
        return self.state_machine.apply(client_order_id, "reconcile", **data)
