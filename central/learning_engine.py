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
