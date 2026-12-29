"""Evaluate matured market-forecast horizons using public Binance Spot candles.

The evaluator is descriptive and read-only with respect to exchanges. It only
updates the Central's own forecast journal; it never places orders.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from typing import Any

from central.market_intelligence import BINANCE_KLINES_URL, MarketDataError, SYMBOL_PATTERN

HORIZONS = {"1h": 3600, "4h": 4 * 3600, "12h": 12 * 3600, "24h": 24 * 3600}
EVALUATION_INTERVAL = "5m"
EVALUATION_INTERVAL_MS = 5 * 60 * 1000
EVALUATION_GRACE_MS = EVALUATION_INTERVAL_MS + 90 * 1000


def _parse_aware(value: Any) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Timestamp da previsão ausente.")
    parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Timestamp da previsão sem fuso horário.")
    return parsed.astimezone(timezone.utc)


def _forecast_anchor(record: dict[str, Any]) -> str:
    """Use the candle-close timestamp matching reference_price, not later receipt time."""
    return str(record.get("last_candle_close_time") or record.get("observed_at") or "")


def _now_utc(now: datetime | None = None) -> datetime:
    value = now or datetime.now(timezone.utc)
    if value.tzinfo is None:
        raise ValueError("O horário de avaliação precisa conter fuso horário.")
    return value.astimezone(timezone.utc)


def matured_pending_horizons(record: dict[str, Any], now: datetime | None = None) -> list[str]:
    observed = _parse_aware(_forecast_anchor(record))
    current = _now_utc(now)
    evaluation = record.get("evaluation") if isinstance(record.get("evaluation"), dict) else {}
    matured = []
    for horizon, seconds in HORIZONS.items():
        state = evaluation.get(horizon)
        if isinstance(state, dict) and state.get("status", "pending") != "pending":
            continue
        target = observed + timedelta(seconds=seconds)
        if current >= target + timedelta(milliseconds=EVALUATION_GRACE_MS):
            matured.append(horizon)
    return matured


def fetch_evaluation_candles(
    symbol: str, observed_at: str, now: datetime | None = None
) -> list[list]:
    """Fetch one bounded 5-minute candle window covering all forecast horizons."""
    symbol = str(symbol or "").strip().upper()
    if not SYMBOL_PATTERN.fullmatch(symbol):
        raise ValueError("Símbolo inválido para avaliar previsão.")
    observed = _parse_aware(observed_at)
    current = _now_utc(now)
    start_ms = int((observed + timedelta(minutes=55)).timestamp() * 1000)
    end_ms = int((observed + timedelta(hours=24, minutes=6, seconds=30)).timestamp() * 1000)
    end_ms = min(end_ms, int(current.timestamp() * 1000))
    if end_ms <= start_ms:
        return []
    query = urlencode({
        "symbol": symbol, "interval": EVALUATION_INTERVAL,
        "startTime": start_ms, "endTime": end_ms, "limit": 300,
    })
    request = Request(
        BINANCE_KLINES_URL + "?" + query,
        headers={"User-Agent": "CentralDeInteligencias/0.3"},
    )
    try:
        with urlopen(request, timeout=6) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise MarketDataError(
            f"Binance Market Data API respondeu HTTP {exc.code} ao avaliar previsões."
        ) from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise MarketDataError(
            f"Falha de rede ou resposta inválida na avaliação ({type(exc).__name__})."
        ) from exc
    if not isinstance(payload, list):
        raise MarketDataError("A fonte retornou candles de avaliação em formato inválido.")
    now_ms = int(current.timestamp() * 1000)
    candles = []
    previous_open = -1
    try:
        for row in payload:
            open_time, close_price, close_time = int(row[0]), float(row[4]), int(row[6])
            if (not math.isfinite(close_price) or close_price <= 0
                    or open_time <= previous_open or close_time <= open_time):
                raise ValueError("Candle de avaliação inconsistente.")
            previous_open = open_time
            if close_time < now_ms:
                candles.append(row)
    except (IndexError, TypeError, ValueError) as exc:
        raise MarketDataError("A Binance retornou candles de avaliação inválidos.") from exc
    return candles


def apply_forecast_evaluation(
    record: dict[str, Any], candles: list[list], now: datetime | None = None,
    source_label: str = "Binance Spot public 5m candle close",
) -> dict[str, Any]:
    """Update only matured pending horizons; retain the original decision unchanged."""
    updated = json.loads(json.dumps(record, ensure_ascii=False))
    observed = _parse_aware(_forecast_anchor(updated))
    current = _now_utc(now)
    evaluation = updated.get("evaluation")
    if not isinstance(evaluation, dict):
        evaluation = {}
    decision = updated.get("decision") if isinstance(updated.get("decision"), dict) else {}
    direction = decision.get("direction")
    try:
        reference = float(updated.get("reference_price"))
        if not math.isfinite(reference) or reference <= 0:
            reference = None
    except (TypeError, ValueError):
        reference = None

    for horizon, seconds in HORIZONS.items():
        state = evaluation.get(horizon)
        if not isinstance(state, dict):
            state = {"status": "pending"}
        if state.get("status", "pending") != "pending":
            evaluation[horizon] = state
            continue
        target = observed + timedelta(seconds=seconds)
        if current < target + timedelta(milliseconds=EVALUATION_GRACE_MS):
            evaluation[horizon] = state
            continue
        if reference is None:
            evaluation[horizon] = {
                "status": "unavailable", "reason": "Preço de referência ausente ou inválido.",
                "target_at": target.isoformat(), "evaluated_at": current.isoformat(),
            }
            continue
        matching = []
        for row in candles:
            try:
                close_time = int(row[6])
                close_price = float(row[4])
            except (IndexError, TypeError, ValueError):
                continue
            if (close_time >= int(target.timestamp() * 1000)
                    and close_time <= int(target.timestamp() * 1000) + EVALUATION_GRACE_MS
                    and math.isfinite(close_price) and close_price > 0):
                matching.append((close_time, close_price))
        if not matching:
            evaluation[horizon] = {
                "status": "unavailable",
                "reason": "Nenhum candle fechado foi encontrado na janela de avaliação de até 6m30s após o horizonte.",
                "target_at": target.isoformat(), "evaluated_at": current.isoformat(),
            }
            continue
        close_time, observed_price = min(matching, key=lambda item: item[0])
        raw_return = (observed_price / reference - 1.0) * 100.0
        directional_return = raw_return if direction == "long" else (
            -raw_return if direction == "short" else None
        )
        evaluation[horizon] = {
            "status": "evaluated",
            "target_at": target.isoformat(),
            "observed_candle_close_time": datetime.fromtimestamp(
                close_time / 1000, timezone.utc
            ).isoformat(),
            "observed_price": observed_price,
            "return_pct": round(raw_return, 6),
            "directional_return_pct": (
                round(directional_return, 6) if directional_return is not None else None
            ),
            "direction_correct": (
                None if directional_return is None or abs(directional_return) <= 1e-9
                else directional_return > 0
            ),
            "source": source_label,
            "return_basis": "Gross price change; excludes fees, spread, funding and slippage.",
            "evaluated_at": current.isoformat(),
        }

    updated["evaluation"] = evaluation
    statuses = []
    for horizon in HORIZONS:
        state = evaluation.get(horizon)
        statuses.append(state.get("status", "pending") if isinstance(state, dict) else "pending")
    if any(value == "pending" for value in statuses):
        updated["evaluation_status"] = "pending"
    elif all(value == "evaluated" for value in statuses):
        updated["evaluation_status"] = "completed"
    elif any(value == "evaluated" for value in statuses):
        updated["evaluation_status"] = "partial"
    else:
        updated["evaluation_status"] = "unavailable"
    updated["evaluation_last_checked_at"] = current.isoformat()
    return updated


def evaluate_market_forecast(
    record: dict[str, Any], now: datetime | None = None
) -> dict[str, Any]:
    """Evaluate only against the same supported source; never proxy MT5/CSV with Binance."""
    source = str(record.get("source") or "").strip()
    if source and not source.startswith("Binance Spot"):
        updated = json.loads(json.dumps(record, ensure_ascii=False))
        current = _now_utc(now)
        observed = _parse_aware(_forecast_anchor(updated))
        evaluation = updated.get("evaluation")
        if not isinstance(evaluation, dict):
            evaluation = {}
        reason = (
            "Avaliação histórica automática ainda suporta somente Binance Spot. "
            "Nenhum feed de outra corretora será usado como proxy."
        )
        for horizon, seconds in HORIZONS.items():
            state = evaluation.get(horizon)
            if not isinstance(state, dict) or state.get("status", "pending") == "pending":
                evaluation[horizon] = {
                    "status": "unavailable", "reason": reason,
                    "target_at": (observed + timedelta(seconds=seconds)).isoformat(),
                    "evaluated_at": current.isoformat(),
                }
        updated["evaluation"] = evaluation
        statuses = [
            evaluation.get(horizon, {}).get("status", "pending")
            for horizon in HORIZONS
        ]
        if all(value == "evaluated" for value in statuses):
            updated["evaluation_status"] = "completed"
        elif any(value == "evaluated" for value in statuses):
            updated["evaluation_status"] = "partial"
        else:
            updated["evaluation_status"] = "unavailable"
        updated["evaluation_last_checked_at"] = current.isoformat()
        return updated
    matured = matured_pending_horizons(record, now)
    if not matured:
        return record
    candles = fetch_evaluation_candles(record.get("symbol", ""), _forecast_anchor(record), now)
    return apply_forecast_evaluation(record, candles, now)
