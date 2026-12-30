"""Local-only execution state machine and deterministic gateway simulator.

This module has no network client, broker adapter, credentials, or live-order path.
"""
from __future__ import annotations

from copy import deepcopy
from decimal import Decimal, InvalidOperation
from typing import Any


class StateTransitionError(ValueError):
    """Raised when an event is not valid for the current order state."""


class ExecutionStateMachine:
    """In-memory state machine for simulated orders; live execution is impossible."""

    TERMINAL_STATES = frozenset({"rejected", "expired", "invalidated", "canceled", "filled"})
    RECONCILABLE_STATES = frozenset({"unknown", "reconciliation_required"})

    def __init__(self, *, execution_enabled: bool = False) -> None:
        if execution_enabled is not False:
            raise ValueError("Execução real não pode ser habilitada.")
        self.execution_enabled = False
        self._orders: dict[str, dict[str, Any]] = {}
        self._audit: list[dict[str, Any]] = []
        self._event_ids: set[tuple[str, str]] = set()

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
        elif event == "reconcile_mismatch":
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
        filled = Decimal(order["filled_quantity"]) + amount
        total = Decimal(order["quantity"])
        if filled > total:
            raise StateTransitionError("Execução acumulada excede a quantidade aprovada.")
        previous_notional = Decimal(order["average_fill_price"] or "0") * Decimal(order["filled_quantity"])
        average = (previous_notional + price * amount) / filled
        order["filled_quantity"] = self._format(filled)
        order["remaining_quantity"] = self._format(total - filled)
        order["average_fill_price"] = self._format(average)
        order["state"] = "filled" if filled == total else "partially_filled"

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
            order["filled_quantity"] = self._format(filled)
            order["remaining_quantity"] = self._format(total - filled)
        elif status == "acknowledged" and Decimal(order["filled_quantity"]) > 0:
            raise ValueError("Reconciliação não pode apagar fills locais.")
        order["state"] = status
        order["reason"] = None

    def get(self, client_order_id: str) -> dict[str, Any]:
        return deepcopy(self._get(client_order_id))

    def all_orders(self) -> list[dict[str, Any]]:
        return [deepcopy(item) for item in self._orders.values()]

    def audit_events(self) -> list[dict[str, Any]]:
        return deepcopy(self._audit)

    def _get(self, client_order_id: str) -> dict[str, Any]:
        try:
            return self._orders[client_order_id]
        except KeyError as exc:
            raise KeyError("Ordem simulada não encontrada.") from exc

    def _record(self, client_order_id: str, event: str, details: dict[str, Any]) -> None:
        self._audit.append({"client_order_id": client_order_id, "event": event, **details})

class SimulatedExecutionGateway:
    """Deterministic gateway facade; it never sends a request outside this process."""

    def __init__(self, *, execution_enabled: bool = False) -> None:
        if execution_enabled is not False:
            raise ValueError("Gateway simulado não permite execução real.")
        self.execution_enabled = False
        self.state_machine = ExecutionStateMachine()

    def submit(self, *, client_order_id: str, payload_hash: str, quantity: Any,
               dry_run_result: dict[str, Any],
               kill_switch_active: bool | None) -> dict[str, Any]:
        if kill_switch_active is not False:
            raise StateTransitionError("Gateway bloqueado: kill switch ativo ou indisponível.")
        if (
            not isinstance(dry_run_result, dict)
            or dry_run_result.get("state") != "dry_run_ready"
            or dry_run_result.get("payload_hash") != payload_hash
            or dry_run_result.get("execution_enabled") is not False
            or dry_run_result.get("broker_request_sent") is not False
            or dry_run_result.get("live_execution_available") is not False
        ):
            raise StateTransitionError("Gateway bloqueado: resultado dry-run ausente, inválido ou divergente.")
        existing = next(
            (item for item in self.state_machine.all_orders()
             if item["client_order_id"] == client_order_id),
            None,
        )
        if existing is not None:
            expected_quantity = self.state_machine._format(
                self.state_machine._positive_decimal(quantity, "Quantidade")
            )
            if existing["payload_hash"] != payload_hash or existing["quantity"] != expected_quantity:
                raise StateTransitionError("Conflito de idempotência: ID já usado com dados diferentes.")
            return existing
        self.state_machine.create(client_order_id, payload_hash, quantity)
        for event in ("approve", "preflight_passed", "submit"):
            self.state_machine.apply(client_order_id, event)
        return self.state_machine.apply(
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
