"""Auditable feedback loop for market hypotheses.

This module measures past directional hypotheses; it does not train a predictive
model, produce calibrated probabilities, or alter trading rules automatically.
"""
from __future__ import annotations

import math
import re
from datetime import datetime, timezone
from typing import Any

_SYMBOL = re.compile(r"^[A-Z0-9]{5,20}$")
_INTERVALS = {"1m","3m","5m","15m","30m","1h","2h","4h","6h","8h","12h","1d","3d","1w","1M"}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_observation(data: dict[str, Any]) -> dict[str, Any]:
    symbol = str(data.get("symbol", "")).strip().upper()
    interval = str(data.get("interval", "")).strip()
    direction = str(data.get("expected_direction", "")).strip().lower()
    try:
        entry = float(data.get("entry_price"))
    except (TypeError, ValueError) as exc:
        raise ValueError("Preço de referência inválido.") from exc
    if not _SYMBOL.fullmatch(symbol):
        raise ValueError("Símbolo inválido.")
    if interval not in _INTERVALS:
        raise ValueError("Intervalo inválido.")
    if direction not in {"up", "down"}:
        raise ValueError("Direção esperada deve ser up ou down.")
    if not math.isfinite(entry) or entry <= 0:
        raise ValueError("Preço de referência deve ser positivo e finito.")
    thesis = str(data.get("thesis", "")).strip()
    invalidation = str(data.get("invalidation", "")).strip()
    if len(thesis) < 10 or len(thesis) > 2000:
        raise ValueError("A hipótese deve conter entre 10 e 2000 caracteres.")
    if len(invalidation) < 5 or len(invalidation) > 1000:
        raise ValueError("A condição de invalidação deve conter entre 5 e 1000 caracteres.")
    confidence = str(data.get("confidence", "not_assessed")).strip()
    review_horizon = str(data.get("review_horizon", "manual")).strip()
    if review_horizon not in {"1 candle", "4 candles", "24 hours", "7 days", "manual"}:
        raise ValueError("Horizonte de revisão inválido.")
    if confidence not in {"low", "medium", "high", "not_assessed"}:
        raise ValueError("Confiança deve ser low, medium, high ou not_assessed.")
    return {
        "kind": "learning_observation",
        "symbol": symbol,
        "interval": interval,
        "expected_direction": direction,
        "entry_price": entry,
        "thesis": thesis,
        "invalidation": invalidation,
        "confidence": confidence,
        "review_horizon": review_horizon,
        "status": "open",
        "created_at": _now(),
        "resolved_at": None,
        "realized_price": None,
        "outcome": None,
    }


def resolve_observation(observation: dict[str, Any], realized_price: float) -> dict[str, Any]:
    if observation.get("kind") != "learning_observation":
        raise ValueError("Registro não é uma hipótese de aprendizado.")
    if observation.get("status") != "open":
        raise ValueError("A hipótese já foi encerrada.")
    try:
        price = float(realized_price)
        entry = float(observation["entry_price"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ValueError("Preço realizado inválido.") from exc
    if not math.isfinite(price) or price <= 0:
        raise ValueError("Preço realizado deve ser positivo e finito.")
    if not math.isfinite(entry) or entry <= 0:
        raise ValueError("Preço de referência armazenado é inválido.")
    direction = observation.get("expected_direction")
    outcome = "neutral" if price == entry else (
        "correct" if (price > entry if direction == "up" else price < entry) else "incorrect"
    )
    updated = dict(observation)
    updated.update({
        "status": "resolved",
        "realized_price": price,
        "outcome": outcome,
        "realized_return_pct": round((price / entry - 1) * 100, 6),
        "resolved_at": _now(),
    })
    return updated


def summarize_observations(observations: list[dict[str, Any]]) -> dict[str, Any]:
    valid = [x for x in observations if x.get("kind") == "learning_observation"]
    closed = [x for x in valid if x.get("status") == "resolved"]
    directional = [x for x in closed if x.get("outcome") in {"correct", "incorrect"}]
    correct = sum(x["outcome"] == "correct" for x in directional)
    count = len(directional)
    neutral = sum(x.get("outcome") == "neutral" for x in closed)
    return {
        "total": len(valid),
        "open": sum(x.get("status") == "open" for x in valid),
        "resolved": len(closed),
        "directional_resolved": count,
        "neutral": neutral,
        "correct": correct,
        "incorrect": count - correct,
        "directional_accuracy_pct": round(correct / count * 100, 2) if count else None,
        "sample_quality": "insufficient" if count < 30 else "descriptive_only",
        "warning": (
            "Amostra direcional pequena: não inferir vantagem estatística. Resultados neutros são excluídos da precisão." if count < 30
            else "Métrica histórica descritiva; resultados neutros são excluídos da precisão. Não garante desempenho futuro nem prova causalidade."
        ),
        "by_symbol": _group_accuracy(directional, "symbol"),
        "by_interval": _group_accuracy(directional, "interval"),
        "by_confidence": _group_accuracy(directional, "confidence"),
    }


def _group_accuracy(items: list[dict[str, Any]], field: str) -> dict[str, dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = {}
    for item in items:
        groups.setdefault(str(item.get(field, "unknown")), []).append(item)
    return {
        key: {
            "resolved": len(group),
            "correct": sum(x.get("outcome") == "correct" for x in group),
            "accuracy_pct": round(sum(x.get("outcome") == "correct" for x in group) / len(group) * 100, 2),
        }
        for key, group in sorted(groups.items())
    }

def summarize_trade_feedback(
    trades: list[dict[str, Any]], symbol: str, interval: str, limit: int = 20,
) -> dict[str, Any]:
    """Summarize only closed paper trades for the same symbol/timeframe.

    This is retrospective evidence for agent review, not a training label,
    probability estimate, or automatic strategy adjustment.
    """
    normalized_symbol = str(symbol).strip().upper()
    normalized_interval = str(interval).strip()
    matched = [
        item for item in trades
        if item.get("kind") == "paper_trade"
        and item.get("status") == "closed"
        and str(item.get("symbol", "")).upper() == normalized_symbol
        and str(item.get("interval") or "") == normalized_interval
    ]
    matched.sort(key=lambda item: item.get("closed_at") or item.get("created_at") or "")
    selected = matched[-max(1, min(int(limit), 50)):]
    wins = [item for item in selected if float(item.get("net_pnl") or 0) > 0]
    losses = [item for item in selected if float(item.get("net_pnl") or 0) < 0]
    returns = [float(item["return_pct"]) for item in selected if item.get("return_pct") is not None]
    r_values = [float(item["r_multiple"]) for item in selected if item.get("r_multiple") is not None]
    examples = [{
        "closed_at": str(item.get("closed_at") or "")[:32],
        "net_pnl": item.get("net_pnl"),
        "return_pct": item.get("return_pct"),
        "r_multiple": item.get("r_multiple"),
        "exit_reason": item.get("exit_reason"),
        "thesis": str(item.get("thesis") or "")[:180],
        "invalidation": str(item.get("invalidation") or "")[:120],
    } for item in selected[-5:]]
    count = len(selected)
    return {
        "status": "available" if count else "no_matching_closed_paper_trades",
        "symbol": normalized_symbol,
        "interval": normalized_interval,
        "sample_size": count,
        "wins": len(wins),
        "losses": len(losses),
        "breakeven": count - len(wins) - len(losses),
        "net_pnl_total": round(sum(float(item.get("net_pnl") or 0) for item in selected), 8),
        "win_rate_pct": round(len(wins) / count * 100, 2) if count else None,
        "average_return_pct": round(sum(returns) / len(returns), 6) if returns else None,
        "average_r_multiple": round(sum(r_values) / len(r_values), 6) if r_values else None,
        "sample_quality": "insufficient" if count < 30 else "descriptive_only",
        "warning": (
            "Sem amostra comparável." if count == 0 else
            "Amostra pequena: use apenas para formular perguntas e revisar erros; não inferir vantagem estatística." if count < 30 else
            "Estatística descritiva retrospectiva; não é probabilidade futura nem prova de causalidade."
        ),
        "recent_examples": examples,
    }



def summarize_forecast_feedback(
    forecasts: list[dict[str, Any]],
    symbol: str | None = None,
    interval: str | None = None,
    source: str | None = None,
) -> dict[str, Any]:
    """Summarize evaluated forecast outcomes as descriptive, non-probabilistic memory."""
    normalized_symbol = str(symbol).strip().upper() if symbol else None
    normalized_interval = str(interval).strip() if interval else None
    normalized_source = str(source).strip() if source else None
    matched = []
    for item in forecasts:
        if item.get("kind") != "market_forecast":
            continue
        if normalized_symbol and str(item.get("symbol", "")).upper() != normalized_symbol:
            continue
        if normalized_interval and str(item.get("interval", "")) != normalized_interval:
            continue
        if normalized_source and str(item.get("source", "")) != normalized_source:
            continue
        matched.append(item)
    matched.sort(key=lambda item: str(item.get("created_at") or item.get("observed_at") or ""))

    by_horizon: dict[str, dict[str, Any]] = {}
    all_examples = []
    any_evaluated = False
    for horizon in ("1h", "4h", "12h", "24h"):
        outcomes = []
        for forecast in matched:
            evaluation = (forecast.get("evaluation") or {}).get(horizon) or {}
            if evaluation.get("status") != "evaluated":
                continue
            correct = evaluation.get("direction_correct")
            if not isinstance(correct, bool):
                continue
            outcomes.append((forecast, evaluation, correct))
        count = len(outcomes)
        correct_count = sum(1 for _, _, correct in outcomes if correct)
        any_evaluated = any_evaluated or bool(count)
        directional_returns = [
            float(evaluation["directional_return_pct"])
            for _, evaluation, _ in outcomes
            if isinstance(evaluation.get("directional_return_pct"), (int, float))
            and math.isfinite(float(evaluation["directional_return_pct"]))
        ]
        by_horizon[horizon] = {
            "evaluated": count,
            "correct": correct_count,
            "incorrect": count - correct_count,
            "directional_accuracy_pct": round(correct_count / count * 100, 2) if count else None,
            "average_directional_return_pct": (
                round(sum(directional_returns) / len(directional_returns), 6)
                if directional_returns else None
            ),
            "sample_quality": "insufficient" if count < 30 else "descriptive_only",
            "warning": (
                "Amostra insuficiente; não inferir vantagem estatística nem probabilidade futura."
                if count < 30 else
                "Precisão histórica descritiva; não é probabilidade calibrada nem prova de vantagem futura."
            ),
        }
        for forecast, evaluation, correct in outcomes[-5:]:
            all_examples.append({
                "created_at": str(forecast.get("created_at") or forecast.get("observed_at") or "")[:32],
                "symbol": forecast.get("symbol"),
                "interval": forecast.get("interval"),
                "source": forecast.get("source"),
                "horizon": horizon,
                "direction": (forecast.get("decision") or {}).get("direction"),
                "reference_price": forecast.get("reference_price"),
                "observed_price": evaluation.get("observed_price"),
                "direction_correct": correct,
                "directional_return_pct": evaluation.get("directional_return_pct"),
            })

    all_examples.sort(key=lambda item: item.get("created_at", ""))
    return {
        "status": "available" if any_evaluated else "no_matching_evaluated_forecasts",
        "symbol": normalized_symbol,
        "interval": normalized_interval,
        "source": normalized_source,
        "forecast_count": len(matched),
        "evaluated_outcomes": sum(item["evaluated"] for item in by_horizon.values()),
        "by_horizon": by_horizon,
        "recent_examples": all_examples[-8:],
        "warning": (
            "Memória retrospectiva descritiva. Amostras pequenas não demonstram vantagem estatística; "
            "não converter acurácia histórica em probabilidade de acerto futura."
        ),
    }
