"""Persistent journal of market-analysis decisions for later statistical evaluation."""
from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any


def build_market_forecast(snapshot: dict[str, Any], review: dict[str, Any]) -> dict[str, Any]:
    """Build a compact, auditable forecast record; never upgrades a blocked plan."""
    symbol = str(snapshot.get("symbol", "")).strip().upper()
    interval = str(snapshot.get("interval", "")).strip()
    try:
        reference_price = float(snapshot.get("price"))
        if not math.isfinite(reference_price) or reference_price <= 0:
            reference_price = None
    except (TypeError, ValueError):
        reference_price = None
    if not symbol or not interval:
        raise ValueError("Ativo ou intervalo ausente para registrar a previsão.")
    observed_at = snapshot.get("observed_at")
    candle_close = snapshot.get("last_candle_close_time")
    timestamps_valid = (
        isinstance(observed_at, str) and bool(observed_at.strip())
        and isinstance(candle_close, str) and bool(candle_close.strip())
    )

    manager = review.get("manager") if isinstance(review.get("manager"), dict) else {}
    roles = review.get("roles") if isinstance(review.get("roles"), list) else []
    specialists = [x for x in roles if isinstance(x, dict) and x.get("agent") != manager.get("agent")]
    all_specialists_complete = len(specialists) == 2 and all(
        x.get("status") == "concluído" for x in specialists
    )
    manager_complete = manager.get("status") == "concluído"
    plan = review.get("trade_plan") if isinstance(review.get("trade_plan"), dict) else {}
    if not plan and isinstance(manager.get("trade_plan"), dict):
        plan = manager["trade_plan"]

    decision_status = "sem_entrada"
    decision_reason = str(plan.get("reason") or "Nenhuma proposta operacional validada.")[:500]
    direction = plan.get("direction")
    entry = stop = target = rr = None
    if plan.get("status") == "proposta" and manager_complete and all_specialists_complete:
        independent_validation = review.get("independent_validation") if isinstance(review.get("independent_validation"), dict) else {}
        reviewer_gate = review.get("reviewer_gate") if isinstance(review.get("reviewer_gate"), dict) else {}
        synthesis_gate = review.get("synthesis_gate") if isinstance(review.get("synthesis_gate"), dict) else {}
        if (independent_validation.get("status") != "passed"
                or reviewer_gate.get("status") != "clear"
                or synthesis_gate.get("status") != "clear"):
            decision_reason = "Plano bloqueado pelo diário: validação independente, Revisor Cético e Síntese precisam liberar a proposta."
        elif reference_price is None or not timestamps_valid:
            decision_reason = "Plano rejeitado pelo diário: preço de referência ou timestamps ausentes/inválidos."
        else:
            try:
                entry, stop, target = (float(plan.get(k)) for k in ("entry", "stop_loss", "take_profit"))
                plan_reference = float(plan.get("reference_price", reference_price))
                risk = abs(entry - stop)
                reward = abs(target - entry)
                rr = reward / risk if risk else 0.0
                valid_numbers = all(math.isfinite(x) and x > 0 for x in (entry, stop, target, plan_reference))
                valid_direction = direction in {"long", "short"}
                valid_geometry = (
                    stop < entry < target if direction == "long" else
                    target < entry < stop if direction == "short" else False
                )
                stop_correct_side = (
                    stop < reference_price if direction == "long" else
                    stop > reference_price if direction == "short" else False
                )
                reference_matches = math.isclose(plan_reference, reference_price, rel_tol=1e-8, abs_tol=1e-8)
                if (valid_numbers and valid_direction and valid_geometry and stop_correct_side
                        and reference_matches and rr >= 1.5):
                    decision_status = "proposta"
                    decision_reason = str(plan.get("reason") or "Plano validado pelo Gerente-Geral.")[:500]
                else:
                    decision_reason = "Plano rejeitado pelo diário: níveis, referência, direção ou risco-retorno inválidos."
                    entry = stop = target = rr = None
            except (TypeError, ValueError, OverflowError):
                decision_reason = "Plano rejeitado pelo diário: níveis numéricos ausentes ou inválidos."
    elif plan.get("status") == "proposta" and not all_specialists_complete:
        decision_reason = "Registro bloqueado: os dois agentes especialistas obrigatórios não concluíram."
    elif plan.get("status") == "proposta" and not manager_complete:
        decision_reason = "Registro bloqueado: Gerente-Geral não concluiu."

    raw_manual_signal = review.get("manual_signal")
    manual_signal_record = None
    if isinstance(raw_manual_signal, dict) and raw_manual_signal.get("status") == "manual_only":
        def finite_signal_number(key: str) -> float | None:
            try:
                value = float(raw_manual_signal.get(key))
                return value if math.isfinite(value) else None
            except (TypeError, ValueError, OverflowError):
                return None
        manual_signal_record = {
            "status": "manual_only",
            "source": str(raw_manual_signal.get("source") or snapshot.get("source") or "unknown")[:160],
            "direction": str(raw_manual_signal.get("direction") or "")[:20] or None,
            "entry": finite_signal_number("entry"),
            "stop_loss": finite_signal_number("stop_loss"),
            "take_profit": finite_signal_number("take_profit"),
            "risk_reward": finite_signal_number("risk_reward"),
            "reason": str(raw_manual_signal.get("reason") or "")[:500],
            "invalidation": str(raw_manual_signal.get("invalidation") or "")[:500],
            "execution": "manual_by_CEO_only",
        }

    role_audit = [{
        "agent": str(x.get("agent", ""))[:100],
        "group": str(x.get("group", ""))[:100],
        "status": str(x.get("status", ""))[:30],
        "provider": str(x.get("provider") or "")[:80] or None,
        "model": str(x.get("model") or "")[:120] or None,
        "fallback_from": str(x.get("fallback_from") or "")[:80] or None,
        "fallback_reason": str(x.get("fallback_reason") or "")[:240] or None,
        "fallback_attempt": str(x.get("fallback_attempt") or "")[:120] or None,
        "latency_ms": x.get("latency_ms"),
        "finding": str(x.get("finding", ""))[:700],
        "rate_limits": x.get("rate_limits") if isinstance(x.get("rate_limits"), dict) else {},
    } for x in roles if isinstance(x, dict)]

    return {
        "kind": "market_forecast",
        "symbol": symbol,
        "market": str(snapshot.get("market") or "Binance Spot"),
        "interval": interval,
        "source": str(snapshot.get("source") or "unknown")[:160],
        "market_data_source": str(snapshot.get("market_data_source") or "unknown")[:160],
        "observed_at": observed_at,
        "last_candle_close_time": candle_close,
        "reference_price": reference_price,
        "market_context": {
            "bias": snapshot.get("bias"),
            "indicators": snapshot.get("indicators") if isinstance(snapshot.get("indicators"), dict) else {},
            "levels": snapshot.get("levels") if isinstance(snapshot.get("levels"), dict) else {},
            "liquidity_status": snapshot.get("liquidity_status"),
            "liquidity": snapshot.get("liquidity") if isinstance(snapshot.get("liquidity"), dict) else None,
        },
        "calculation_audit": (
            snapshot.get("calculation_audit")
            if isinstance(snapshot.get("calculation_audit"), dict) else {}
        ),
"independent_validation": review.get("independent_validation") if isinstance(review.get("independent_validation"), dict) else {"status": "not_run"},
        "reviewer_gate": review.get("reviewer_gate") if isinstance(review.get("reviewer_gate"), dict) else {"status": "not_run"},
        "synthesis_gate": review.get("synthesis_gate") if isinstance(review.get("synthesis_gate"), dict) else {"status": "not_run"},
        "provider": str(review.get("provider") or "unknown")[:80],
        "model": str(review.get("model") or "unknown")[:120],
        "workflow": str(review.get("workflow") or "unknown")[:120],
        "manager_status": str(manager.get("status") or "indisponível")[:30],
        "specialists_total": len(specialists),
        "specialists_completed": sum(x.get("status") == "concluído" for x in specialists),
        "roles": role_audit,
        "decision_status": decision_status,
        "manual_signal": manual_signal_record,
        "decision": {
            "direction": direction if decision_status == "proposta" else None,
            "entry": entry if decision_status == "proposta" else None,
            "stop_loss": stop if decision_status == "proposta" else None,
            "take_profit": target if decision_status == "proposta" else None,
            "risk_reward": round(rr, 2) if decision_status == "proposta" else None,
            "reason": decision_reason,
            "invalidation": str(plan.get("invalidation") or "")[:500],
        },
        "evaluation_status": "pending",
        "evaluation": {
            horizon: {"status": "pending", "observed_price": None, "return_pct": None, "evaluated_at": None}
            for horizon in ("1h", "4h", "12h", "24h")
        },
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
