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
    symbol: str, observed_at: str, now: datetime | None = None,
    market_data_source: str = "Binance Spot",
) -> list[list]:
    """Fetch source-specific closed 5m candles; never substitute another venue."""
    symbol = str(symbol or "").strip().upper()
    source = str(market_data_source or "").strip()
    if source.startswith("Kraken Spot"):
        from central.kraken_spot import fetch_spot_ohlc
        try:
            candles, _ = fetch_spot_ohlc(symbol, "5m", 500)
            return candles
        except Exception as exc:
            raise MarketDataError("Falha ao obter candles 5m da Kraken para avaliar previsão (" + type(exc).__name__ + ").") from exc
    if source.startswith("OKX Spot"):
        from central.okx_spot import fetch_spot_ohlc
        try:
            candles, _ = fetch_spot_ohlc(symbol, "5m", 500)
            return candles
        except Exception as exc:
            raise MarketDataError("Falha ao obter candles 5m da OKX para avaliar previsão (" + type(exc).__name__ + ").") from exc
    if not (source == "Binance Spot" or source.startswith("Binance Spot ")):
        raise ValueError("Fonte sem avaliador histórico público autorizado.")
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
            "market_data_source": _forecast_market_data_source(updated),
            "evaluation_interval": (
                EVALUATION_INTERVAL
                if _forecast_market_data_source(updated).startswith(("Binance Spot", "Kraken Spot", "OKX Spot"))
                else str(updated.get("interval") or "unknown")
            ),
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


def _forecast_market_data_source(record: dict[str, Any]) -> str:
    """Prefer the structured source; use the human label only for legacy records."""
    structured = str(record.get("market_data_source") or "").strip()
    if structured and structured.lower() not in {"unknown", "none"}:
        return structured
    legacy = str(record.get("source") or "").strip()
    if legacy.startswith("Binance Spot"):
        return "Binance Spot"
    if legacy.startswith("MetaTrader5"):
        return "MetaTrader5"
    if legacy.startswith("Manual CSV:"):
        return legacy
    return legacy or "unknown"


def _evaluation_status(evaluation: dict[str, Any]) -> str:
    statuses = [
        evaluation.get(horizon, {}).get("status", "pending")
        if isinstance(evaluation.get(horizon), dict) else "pending"
        for horizon in HORIZONS
    ]
    if any(value == "pending" for value in statuses):
        return "pending"
    if all(value == "evaluated" for value in statuses):
        return "completed"
    if any(value == "evaluated" for value in statuses):
        return "partial"
    return "unavailable"


def evaluate_market_forecast(
    record: dict[str, Any], now: datetime | None = None
) -> dict[str, Any]:
    """Evaluate only matured horizons and never substitute Binance for another source."""
    matured = matured_pending_horizons(record, now)
    if not matured:
        return record

    source_type = _forecast_market_data_source(record)
    supported_source = source_type.startswith(("Binance Spot", "Kraken Spot", "OKX Spot"))
    if not supported_source:
        updated = json.loads(json.dumps(record, ensure_ascii=False))
        current = _now_utc(now)
        observed = _parse_aware(_forecast_anchor(updated))
        evaluation = updated.get("evaluation")
        if not isinstance(evaluation, dict):
            evaluation = {}
        reason = (
            "Fonte histórica não disponível para avaliação automática. "
            "A Central não usa candles de outra corretora como proxy de MT5, CSV ou origem desconhecida."
        )
        for horizon in matured:
            state = evaluation.get(horizon)
            if not isinstance(state, dict) or state.get("status", "pending") == "pending":
                seconds = HORIZONS[horizon]
                evaluation[horizon] = {
                    "status": "unavailable",
                    "reason": reason,
                    "target_at": (observed + timedelta(seconds=seconds)).isoformat(),
                    "evaluated_at": current.isoformat(),
                    "market_data_source": source_type,
                }
        updated["evaluation"] = evaluation
        updated["evaluation_status"] = _evaluation_status(evaluation)
        updated["evaluation_last_checked_at"] = current.isoformat()
        return updated

    candles = fetch_evaluation_candles(
        record.get("symbol", ""), _forecast_anchor(record), now,
        market_data_source=source_type,
    )
    return apply_forecast_evaluation(
        record, candles, now,
        source_label=source_type + " public 5m candle close",
    )


def _wilson_interval(correct: int, total: int, z: float = 1.96) -> tuple[float, float]:
    if total <= 0:
        return (0.0, 0.0)
    proportion = correct / total
    denominator = 1 + z * z / total
    center = (proportion + z * z / (2 * total)) / denominator
    margin = z * math.sqrt(
        proportion * (1 - proportion) / total + z * z / (4 * total * total)
    ) / denominator
    return (max(0.0, center - margin) * 100, min(1.0, center + margin) * 100)


def summarize_forecast_performance(
    records: list[dict[str, Any]],
    min_samples: int = 30,
    larger_sample: int = 100,
) -> dict[str, Any]:
    """Aggregate evaluated directional outcomes without overstating small samples.

    Results remain separated by symbol, timeframe, market-data source, AI provider,
    market regime, direction and horizon. Accuracy and return summaries are withheld below
    the minimum sample threshold; larger samples remain descriptive.
    """
    if not isinstance(records, list):
        raise ValueError("O diário de previsões precisa ser uma lista.")
    if (not isinstance(min_samples, int) or isinstance(min_samples, bool)
            or min_samples < 1 or not isinstance(larger_sample, int)
            or isinstance(larger_sample, bool) or larger_sample < min_samples):
        raise ValueError("Limites de amostra inválidos.")

    grouped: dict[tuple[str, str, str, str, str, str, str], list[tuple[bool, float]]] = {}
    evaluated_horizons = pending_horizons = unavailable_horizons = 0
    neutral_outcomes = non_directional_outcomes = invalid_outcomes = 0

    for record in records:
        if not isinstance(record, dict):
            continue
        decision = record.get("decision") if isinstance(record.get("decision"), dict) else {}
        direction = decision.get("direction")
        context = record.get("market_context") if isinstance(record.get("market_context"), dict) else {}
        regime = str(context.get("bias") or context.get("regime") or "not_recorded")[:80]
        symbol = str(record.get("symbol") or "unknown")[:30]
        interval = str(record.get("interval") or "unknown")[:20]
        source = str(record.get("source") or "unknown")[:160]
        market_data_source = _forecast_market_data_source(record)[:160]
        provider = str(record.get("provider") or "unknown")[:80]
        evaluation = record.get("evaluation") if isinstance(record.get("evaluation"), dict) else {}

        for horizon in HORIZONS:
            state = evaluation.get(horizon)
            if not isinstance(state, dict):
                pending_horizons += 1
                continue
            status = state.get("status", "pending")
            if status == "pending":
                pending_horizons += 1
                continue
            if status == "unavailable":
                unavailable_horizons += 1
                continue
            if status != "evaluated":
                continue
            evaluated_horizons += 1
            if direction not in {"long", "short"}:
                non_directional_outcomes += 1
                continue
            correct = state.get("direction_correct")
            try:
                directional_return = float(state.get("directional_return_pct"))
            except (TypeError, ValueError, OverflowError):
                directional_return = float("nan")
            if not math.isfinite(directional_return) or (correct is not None and not isinstance(correct, bool)):
                invalid_outcomes += 1
                continue
            if correct is None:
                neutral_outcomes += 1
                continue
            key = (symbol, interval, source, market_data_source, provider, regime, direction, horizon)
            grouped.setdefault(key, []).append((correct, directional_return))

    summaries = []
    for key, outcomes in grouped.items():
        symbol, interval, source, market_data_source, provider, regime, direction, horizon = key
        total = len(outcomes)
        correct_count = sum(item[0] for item in outcomes)
        sample_status = (
            "insufficient_sample" if total < min_samples else
            "provisional_sample" if total < larger_sample else
            "larger_sample_not_calibrated"
        )
        if total >= min_samples:
            lower, upper = _wilson_interval(correct_count, total)
            returns = sorted(item[1] for item in outcomes)
            middle = total // 2
            median = returns[middle] if total % 2 else (returns[middle - 1] + returns[middle]) / 2
            accuracy_pct = round(correct_count / total * 100, 4)
            mean_return = round(sum(returns) / total, 6)
            median_return = round(median, 6)
            interval_95 = {"lower_pct": round(lower, 4), "upper_pct": round(upper, 4)}
        else:
            accuracy_pct = mean_return = median_return = None
            interval_95 = None
        summaries.append({
            "symbol": symbol,
            "interval": interval,
            "source": source,
            "market_data_source": market_data_source,
            "provider": provider,
            "regime": regime,
            "direction": direction,
            "horizon": horizon,
            "n": total,
            "correct": correct_count,
            "incorrect": total - correct_count,
            "sample_status": sample_status,
            "accuracy_pct": accuracy_pct,
            "wilson_95_pct": interval_95,
            "mean_directional_return_pct": mean_return,
            "median_directional_return_pct": median_return,
            "return_basis": "Gross directional price change; excludes fees, spread, funding and slippage.",
        })
    summaries.sort(
        key=lambda item: (-item["n"], item["symbol"], item["interval"], item["provider"], item["horizon"])
    )
    groups_count = len(summaries)
    return {
        "records_in_window": len(records),
        "evaluated_horizons": evaluated_horizons,
        "directional_outcomes": sum(item["n"] for item in summaries),
        "neutral_outcomes": neutral_outcomes,
        "non_directional_outcomes": non_directional_outcomes,
        "invalid_outcomes": invalid_outcomes,
        "pending_horizons": pending_horizons,
        "unavailable_horizons": unavailable_horizons,
        "groups_count": groups_count,
        "groups_returned": min(groups_count, 100),
        "insufficient_sample_groups": sum(item["sample_status"] == "insufficient_sample" for item in summaries),
        "provisional_groups": sum(item["sample_status"] == "provisional_sample" for item in summaries),
        "larger_sample_groups": sum(item["sample_status"] == "larger_sample_not_calibrated" for item in summaries),
        "min_samples_for_metrics": min_samples,
        "larger_sample_threshold": larger_sample,
        "groups": summaries[:100],
        "notes": [
            "Grupos nunca são misturados entre ativo, timeframe, fonte de dados, provedor de IA, regime, direção ou horizonte.",
            "Acurácia e retornos médios/medianos ficam ocultos quando n é menor que o limite mínimo.",
            "Intervalos Wilson de 95% mostram incerteza amostral; não corrigem dependência temporal, viés de seleção ou mudança de regime.",
            "Mesmo grupos com 100 ou mais observações permanecem descritivos e não são prova de calibração ou rentabilidade.",
            "Retornos são brutos e direcionais; não representam PnL líquido nem incorporam custos.",
        ],
    }
