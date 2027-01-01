"""Deterministic validation gates for the seven-role market review.

This module independently recomputes indicators and validates timestamps and
order-book arithmetic. It never calls an LLM or places an order.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any



def analyze_price_action(candles: list[dict[str, Any]] | None) -> dict[str, Any]:
    """Derive transparent, conservative price-action observations from OHLCV candles."""
    rows = [row for row in (candles or []) if isinstance(row, dict)]
    valid = []
    for row in rows:
        values = {key: _finite(row.get(key)) for key in ("open", "high", "low", "close")}
        if all(value is not None and value > 0 for value in values.values()):
            if values["high"] >= max(values["open"], values["close"], values["low"]) and values["low"] <= min(values["open"], values["close"]):
                valid.append({**values, "volume": _finite(row.get("volume"))})
    if len(valid) < 3:
        return {"status": "insufficient_ohlc", "reason": "Menos de três candles OHLC válidos; padrões gráficos não podem ser confirmados."}

    recent = valid[-20:]
    closes = [row["close"] for row in recent]
    highs = [row["high"] for row in recent]
    lows = [row["low"] for row in recent]
    midpoint = sum(closes) / len(closes)
    range_pct = (max(highs) - min(lows)) / midpoint * 100 if midpoint else None
    first_half = sum(closes[:max(1, len(closes)//2)]) / max(1, len(closes)//2)
    second = closes[len(closes)//2:]
    second_half = sum(second) / len(second)
    change_pct = (second_half - first_half) / first_half * 100 if first_half else 0.0
    if change_pct > 0.25:
        trend = "altista"
    elif change_pct < -0.25:
        trend = "baixista"
    else:
        trend = "lateral"

    previous, current = valid[-2], valid[-1]
    prev_bear = previous["close"] < previous["open"]
    prev_bull = previous["close"] > previous["open"]
    curr_bull = current["close"] > current["open"]
    curr_bear = current["close"] < current["open"]
    prev_body_low, prev_body_high = sorted((previous["open"], previous["close"]))
    curr_body_low, curr_body_high = sorted((current["open"], current["close"]))
    patterns = []
    if prev_bear and curr_bull and curr_body_low <= prev_body_low and curr_body_high >= prev_body_high:
        patterns.append("engolfo_de_alta")
    if prev_bull and curr_bear and curr_body_low <= prev_body_low and curr_body_high >= prev_body_high:
        patterns.append("engolfo_de_baixa")
    body = abs(current["close"] - current["open"])
    candle_range = current["high"] - current["low"]
    upper_wick = current["high"] - max(current["open"], current["close"])
    lower_wick = min(current["open"], current["close"]) - current["low"]
    if candle_range > 0 and body / candle_range <= 0.10:
        patterns.append("doji")
    elif body > 0 and lower_wick >= body * 2 and upper_wick <= body:
        patterns.append("martelo_potencial")
    elif body > 0 and upper_wick >= body * 2 and lower_wick <= body:
        patterns.append("estrela_cadente_potencial")

    prior = valid[-21:-1] if len(valid) >= 21 else valid[:-1]
    breakout = "sem_rompimento_confirmado"
    if prior:
        prior_high = max(row["high"] for row in prior)
        prior_low = min(row["low"] for row in prior)
        if current["close"] > prior_high:
            breakout = "rompimento_altista_no_fechamento"
        elif current["close"] < prior_low:
            breakout = "rompimento_baixista_no_fechamento"

    return {
        "status": "computed",
        "trend": trend,
        "trend_change_pct_half_window": round(change_pct, 4),
        "consolidation": bool(range_pct is not None and range_pct <= 2.5),
        "range_pct_20": round(range_pct, 4) if range_pct is not None else None,
        "support_zone": round(min(lows), 10),
        "resistance_zone": round(max(highs), 10),
        "support_resistance_zones": _pivot_zone_summary(valid[-60:], current["close"]),
        "breakout": breakout,
        "last_candle_patterns": patterns,
        "pattern_confirmation": "last_closed_ohlc_candle",
        "candles_used": len(recent),
        "note": "Detecção heurística; zonas e padrões precisam de contexto/timeframe e não são sinais de entrada isolados.",
    }


def _finite(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None



def _pivot_zone_summary(candles: list[dict[str, Any]], last_price: float) -> dict[str, Any]:
    """Cluster confirmed two-sided swing pivots into nearby S/R zones.

    A pivot is only counted after two candles have closed on its right. The
    output is descriptive evidence, not a trade signal or institutional order
    block. Clusters are selected by proximity first, then by repeated touches.
    """
    if len(candles) < 5 or last_price <= 0:
        return {"support": None, "resistance": None, "method": "two-sided-pivots"}
    tolerance = max(last_price * 0.0035, 1e-12)
    candidates: dict[str, list[dict[str, float]]] = {"support": [], "resistance": []}
    for index in range(2, len(candles) - 2):
        row = candles[index]
        left = candles[index - 2:index]
        right = candles[index + 1:index + 3]
        body = abs(row["close"] - row["open"])
        lower_wick = min(row["open"], row["close"]) - row["low"]
        upper_wick = row["high"] - max(row["open"], row["close"])
        if (row["low"] <= min(item["low"] for item in left)
                and row["low"] < min(item["low"] for item in right)
                and row["low"] <= last_price):
            candidates["support"].append({
                "price": row["low"],
                "rejection": 1.0 if lower_wick >= max(body, row["high"] - row["low"] * 0.0) * 0.5 and row["close"] > row["low"] else 0.0,
            })
        if (row["high"] >= max(item["high"] for item in left)
                and row["high"] > max(item["high"] for item in right)
                and row["high"] >= last_price):
            candidates["resistance"].append({
                "price": row["high"],
                "rejection": 1.0 if upper_wick >= max(body, 1e-12) * 1.5 and row["close"] < row["high"] else 0.0,
            })

    def choose(points: list[dict[str, float]], side: str) -> dict[str, Any] | None:
        if not points:
            return None
        groups: list[list[dict[str, float]]] = []
        for point in sorted(points, key=lambda item: item["price"]):
            if not groups:
                groups.append([point])
                continue
            center = sum(item["price"] for item in groups[-1]) / len(groups[-1])
            if abs(point["price"] - center) <= tolerance:
                groups[-1].append(point)
            else:
                groups.append([point])
        eligible = [
            group for group in groups
            if (sum(item["price"] for item in group) / len(group) <= last_price if side == "support"
                else sum(item["price"] for item in group) / len(group) >= last_price)
        ]
        if not eligible:
            return None
        selected = min(
            eligible,
            key=lambda group: (
                abs(last_price - sum(item["price"] for item in group) / len(group)),
                -len(group),
            ),
        )
        prices = [item["price"] for item in selected]
        center = sum(prices) / len(prices)
        half_width = max((max(prices) - min(prices)) / 2, center * 0.0005)
        return {
            "low": round(min(min(prices), center - half_width), 10),
            "high": round(max(max(prices), center + half_width), 10),
            "center": round(center, 10),
            "pivot_touches": len(selected),
            "rejections": int(sum(item["rejection"] for item in selected)),
            "distance_pct": round(abs(last_price - center) / last_price * 100, 4),
            "strength": "moderate" if len(selected) >= 3 else "early",
        }

    return {
        "support": choose(candidates["support"], "support"),
        "resistance": choose(candidates["resistance"], "resistance"),
        "method": "confirmed-two-sided-swing-pivots-clustered-within-0.35pct",
        "candles_scanned": len(candles),
        "confirmation": "two candles to the right of each pivot",
    }


def _close(actual: Any, expected: float, tolerance: float) -> bool:
    number = _finite(actual)
    return number is not None and abs(number - expected) <= tolerance


def _parse_datetime(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    raw = value.strip()
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            if len(raw) == 10:
                return parsed.replace(tzinfo=timezone.utc)
            return None
        return parsed.astimezone(timezone.utc)
    except ValueError:
        for pattern in ("%d/%m/%Y", "%Y-%m-%d"):
            try:
                return datetime.strptime(raw[:10], pattern).replace(tzinfo=timezone.utc)
            except ValueError:
                continue
        try:
            parsed = parsedate_to_datetime(raw)
            if parsed.tzinfo is not None:
                return parsed.astimezone(timezone.utc)
        except (TypeError, ValueError, OverflowError):
            pass
    return None


def _rsi_wilder(closes: list[float], period: int = 14) -> float | None:
    if len(closes) < period + 1:
        return None
    changes = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    gains = [max(change, 0.0) for change in changes]
    losses = [max(-change, 0.0) for change in changes]
    average_gain = sum(gains[:period]) / period
    average_loss = sum(losses[:period]) / period
    for gain, loss in zip(gains[period:], losses[period:]):
        average_gain = (average_gain * (period - 1) + gain) / period
        average_loss = (average_loss * (period - 1) + loss) / period
    if average_gain == 0 and average_loss == 0:
        return 50.0
    if average_loss == 0:
        return 100.0
    if average_gain == 0:
        return 0.0
    return 100.0 - (100.0 / (1.0 + average_gain / average_loss))


def _interval_seconds(interval: str) -> int | None:
    units = {"m": 60, "h": 3600, "d": 86400, "w": 604800, "M": 2678400}
    if len(interval) < 2 or interval[-1] not in units or not interval[:-1].isdigit():
        return None
    return int(interval[:-1]) * units[interval[-1]]


def validate_market_snapshot(snapshot: dict[str, Any], now: datetime | None = None) -> dict[str, Any]:
    """Recompute available market arithmetic and fail closed on material mismatch."""
    checks: list[dict[str, str]] = []
    failures: list[str] = []
    inconclusive: list[str] = []

    def add(name: str, status: str, detail: str) -> None:
        checks.append({"name": name, "status": status, "detail": detail[:260]})
        if status == "failed":
            failures.append(name)
        elif status == "inconclusive":
            inconclusive.append(name)

    indicators = snapshot.get("indicators") if isinstance(snapshot.get("indicators"), dict) else {}
    levels = snapshot.get("levels") if isinstance(snapshot.get("levels"), dict) else {}
    audit = snapshot.get("calculation_audit") if isinstance(snapshot.get("calculation_audit"), dict) else {}

    price = _finite(snapshot.get("price"))
    if price is None or price <= 0:
        add("price", "failed", "Preço ausente, não finito ou não positivo.")
    else:
        add("price", "passed", "Preço de referência finito e positivo.")

    closes = audit.get("rsi14_close_values")
    if isinstance(closes, list) and len(closes) >= 51 and all(_finite(x) is not None for x in closes):
        close_values = [float(x) for x in closes]
        candle_count = audit.get("candle_count")
        if isinstance(candle_count, int) and candle_count != len(close_values):
            add("candle_count", "failed", "Quantidade de candles diverge do histórico integral usado no cálculo.")
        elif isinstance(candle_count, int):
            add("candle_count", "passed", "Quantidade de candles confere com o histórico integral.")
        else:
            add("candle_count", "inconclusive", "Contagem de candles ausente na auditoria.")
        if any(value <= 0 for value in close_values):
            add("close_values", "failed", "Histórico contém fechamento não positivo.")
        else:
            add("close_values", "passed", "Todos os fechamentos auditados são positivos.")
        if price is not None and not _close(price, close_values[-1], max(1e-8, abs(price) * 1e-8)):
            add("price_vs_last_close", "failed", "Preço do snapshot diverge do último fechamento auditado.")
        else:
            add("price_vs_last_close", "passed", "Preço coincide com o último fechamento auditado.")

        sma20_values = audit.get("sma20_close_values")
        sma50_values = audit.get("sma50_close_values")
        if isinstance(sma20_values, list) and len(sma20_values) == 20 and all(_finite(x) is not None for x in sma20_values):
            if all(abs(float(a) - b) <= max(1e-8, abs(b) * 1e-10) for a, b in zip(sma20_values, close_values[-20:])):
                add("sma20_audit_window", "passed", "Vetor SMA20 corresponde aos últimos 20 fechamentos do histórico integral.")
            else:
                add("sma20_audit_window", "failed", "Vetor SMA20 não corresponde à janela final do histórico integral.")
        if isinstance(sma50_values, list) and len(sma50_values) == 50 and all(_finite(x) is not None for x in sma50_values):
            if all(abs(float(a) - b) <= max(1e-8, abs(b) * 1e-10) for a, b in zip(sma50_values, close_values[-50:])):
                add("sma50_audit_window", "passed", "Vetor SMA50 corresponde aos últimos 50 fechamentos do histórico integral.")
            else:
                add("sma50_audit_window", "failed", "Vetor SMA50 não corresponde à janela final do histórico integral.")
        if isinstance(sma20_values, list) and len(sma20_values) == 20 and all(_finite(x) is not None for x in sma20_values):
            expected = sum(float(x) for x in sma20_values) / 20
            if _close(indicators.get("sma20"), expected, max(1e-7, abs(expected) * 1e-8)):
                add("sma20", "passed", "SMA20 recalculada a partir dos 20 fechamentos.")
            else:
                add("sma20", "failed", "SMA20 informada diverge da média independente dos 20 fechamentos.")
        else:
            add("sma20", "inconclusive", "Vetor completo dos 20 fechamentos não foi fornecido.")

        if isinstance(sma50_values, list) and len(sma50_values) == 50 and all(_finite(x) is not None for x in sma50_values):
            expected = sum(float(x) for x in sma50_values) / 50
            if _close(indicators.get("sma50"), expected, max(1e-7, abs(expected) * 1e-8)):
                add("sma50", "passed", "SMA50 recalculada a partir dos 50 fechamentos.")
            else:
                add("sma50", "failed", "SMA50 informada diverge da média independente dos 50 fechamentos.")
        else:
            add("sma50", "inconclusive", "Vetor completo dos 50 fechamentos não foi fornecido.")

        expected_rsi = _rsi_wilder(close_values, 14)
        if expected_rsi is None:
            add("rsi14", "inconclusive", "Histórico insuficiente para recalcular RSI14.")
        elif _close(indicators.get("rsi14"), round(expected_rsi, 2), 0.02):
            add("rsi14", "passed", "RSI14 recalculado independentemente pela suavização de Wilder.")
        else:
            add("rsi14", "failed", "RSI14 informado diverge do recálculo independente de Wilder.")

        highs, lows = audit.get("levels_20_high_values"), audit.get("levels_20_low_values")
        if (isinstance(highs, list) and len(highs) == 20 and isinstance(lows, list) and len(lows) == 20
                and all(_finite(x) is not None for x in highs + lows)):
            if any(float(high) <= 0 or float(low) <= 0 or float(high) < float(low) for high, low in zip(highs, lows)):
                add("ohlc_extremes", "failed", "Extremos OHLC contêm valores não positivos ou máxima abaixo da mínima.")
            else:
                add("ohlc_extremes", "passed", "Extremos OHLC positivos e ordenados.")
            expected_resistance = max(float(x) for x in highs)
            expected_support = min(float(x) for x in lows)
            if (_close(levels.get("resistance_20"), expected_resistance, max(1e-7, abs(expected_resistance) * 1e-8))
                    and _close(levels.get("support_20"), expected_support, max(1e-7, abs(expected_support) * 1e-8))):
                add("support_resistance", "passed", "Máxima e mínima recalculadas dos 20 candles.")
            else:
                add("support_resistance", "failed", "Suporte ou resistência diverge dos extremos auditados.")
        else:
            add("support_resistance", "inconclusive", "Vetores OHLC dos últimos 20 candles incompletos.")

        volumes = audit.get("volume_20_values")
        if isinstance(volumes, list) and len(volumes) == 20 and all(_finite(x) is not None and float(x) >= 0 for x in volumes):
            average_volume = sum(float(x) for x in volumes) / 20
            expected_ratio = float(volumes[-1]) / average_volume if average_volume else None
            volume_matches = _close(snapshot.get("volume"), float(volumes[-1]), 1e-8)
            ratio_matches = (expected_ratio is None and indicators.get("volume_vs_avg20") is None) or (
                expected_ratio is not None and _close(indicators.get("volume_vs_avg20"), round(expected_ratio, 2), 0.011)
            )
            if volume_matches and ratio_matches:
                add("volume_ratio", "passed", "Volume atual e relação com a média de 20 períodos recalculados.")
            else:
                add("volume_ratio", "failed", "Volume atual ou relação volume/média diverge dos dados auditados.")
        else:
            add("volume_ratio", "inconclusive", "Vetor de volume dos últimos 20 candles incompleto.")

        if price is not None:
            sma20 = _finite(indicators.get("sma20"))
            sma50 = _finite(indicators.get("sma50"))
            rsi = _finite(indicators.get("rsi14"))
            expected_bias = "neutro"
            if sma20 is not None and sma50 is not None and rsi is not None:
                if price > sma20 > sma50 and 50 <= rsi < 70:
                    expected_bias = "altista"
                elif price < sma20 < sma50 and 30 < rsi <= 50:
                    expected_bias = "baixista"
                if snapshot.get("bias") == expected_bias:
                    add("bias_consistency", "passed", "Viés corresponde às regras determinísticas de preço, médias e RSI.")
                else:
                    add("bias_consistency", "failed", "Viés informado não corresponde às regras determinísticas do motor técnico.")
    else:
        add("calculation_audit", "inconclusive", "Auditoria completa de fechamentos não foi fornecida; métricas não podem ser verificadas.")

    liquidity = snapshot.get("liquidity")
    if not isinstance(liquidity, dict):
        add("liquidity", "inconclusive", "Livro de ofertas ausente; spread e profundidade não podem ser validados.")
    else:
        bid = _finite(liquidity.get("best_bid"))
        ask = _finite(liquidity.get("best_ask"))
        mid = _finite(liquidity.get("mid_price"))
        bid_depth = _finite(liquidity.get("bid_depth_quote_1pct"))
        ask_depth = _finite(liquidity.get("ask_depth_quote_1pct"))
        spread_bps = _finite(liquidity.get("spread_bps"))
        imbalance = _finite(liquidity.get("depth_imbalance"))
        if any(x is None or x <= 0 for x in (bid, ask, mid)) or bid >= ask:
            add("liquidity_prices", "failed", "Melhor bid/ask ou preço médio ausente, inválido ou livro cruzado.")
        else:
            expected_mid = (bid + ask) / 2
            expected_spread = (ask - bid) / expected_mid * 10000
            if not _close(mid, expected_mid, max(1e-8, abs(expected_mid) * 1e-8)):
                add("liquidity_mid", "failed", "Preço médio diverge da média entre melhor bid e ask.")
            elif spread_bps is None or not _close(spread_bps, round(expected_spread, 4), 0.001):
                add("liquidity_spread", "failed", "Spread em bps diverge do recálculo independente.")
            else:
                add("liquidity_spread", "passed", "Mid-price e spread em bps conferidos independentemente.")
        if bid_depth is None or ask_depth is None or bid_depth < 0 or ask_depth < 0 or bid_depth + ask_depth <= 0:
            add("depth", "failed", "Profundidade bid/ask ausente ou inválida.")
        elif imbalance is None:
            add("depth_imbalance", "failed", "Desequilíbrio de profundidade ausente.")
        else:
            expected_imbalance = (bid_depth - ask_depth) / (bid_depth + ask_depth)
            expected_bias = ("maior profundidade compradora" if expected_imbalance >= 0.10 else
                             "maior profundidade vendedora" if expected_imbalance <= -0.10 else
                             "profundidade relativamente equilibrada")
            if not _close(imbalance, round(expected_imbalance, 4), 0.001):
                add("depth_imbalance", "failed", "Desequilíbrio de profundidade diverge do recálculo independente.")
            elif liquidity.get("depth_side_bias") != expected_bias:
                add("depth_side_bias", "failed", "Rótulo de desequilíbrio não corresponde ao valor calculado.")
            else:
                add("depth", "passed", "Profundidade e desequilíbrio conferidos independentemente.")

    observed = _parse_datetime(snapshot.get("observed_at"))
    candle_close = _parse_datetime(snapshot.get("last_candle_close_time"))
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    current = current.astimezone(timezone.utc)
    if observed is None or candle_close is None:
        add("timestamps", "inconclusive", "Horários de observação ou fechamento ausentes/sem fuso explícito.")
    else:
        observed_age = (current - observed).total_seconds()
        candle_age = (current - candle_close).total_seconds()
        interval_seconds = _interval_seconds(str(snapshot.get("interval", "")))
        if observed_age < -30 or observed_age > 300:
            add("observation_freshness", "failed", "Observação local está futura ou tem mais de cinco minutos.")
        elif candle_age < -30 or interval_seconds is None or candle_age > interval_seconds + 90:
            add("candle_freshness", "failed", "Último candle fechado está fora da janela permitida para o timeframe.")
        else:
            add("timestamps", "passed", "Observação e último candle dentro da janela de atualidade.")

    observed_date = observed.date() if observed else None
    future_dates = []
    unknown_dates = []
    macro = snapshot.get("macro") if isinstance(snapshot.get("macro"), dict) else {}
    macro_indicators = macro.get("indicators") if isinstance(macro.get("indicators"), dict) else {}
    for name, item in macro_indicators.items():
        if not isinstance(item, dict) or item.get("status") != "available":
            continue
        latest = item.get("latest") if isinstance(item.get("latest"), dict) else {}
        parsed = _parse_datetime(latest.get("date"))
        if parsed is None:
            unknown_dates.append("macro:" + str(name))
        elif observed_date and parsed.date() > observed_date:
            future_dates.append("macro:" + str(name))
    news = snapshot.get("official_news") if isinstance(snapshot.get("official_news"), dict) else {}
    for index, item in enumerate(news.get("items", []) if isinstance(news.get("items"), list) else []):
        if not isinstance(item, dict):
            continue
        published = _parse_datetime(item.get("published_at"))
        if published is None:
            unknown_dates.append("news:" + str(index))
        elif observed_date and published.date() > observed_date:
            future_dates.append("news:" + str(index))
    if future_dates:
        add("source_temporal_integrity", "failed", "Há dados macro/notícias posteriores à observação: " + ", ".join(future_dates))
    elif unknown_dates:
        add("source_temporal_integrity", "inconclusive", "Datas de algumas fontes não puderam ser verificadas.")
    else:
        add("source_temporal_integrity", "passed", "Nenhuma fonte disponível é posterior à observação do mercado.")

    status = "failed" if failures else ("passed_with_gaps" if inconclusive else "passed")
    return {
        "status": status,
        "can_propose": not failures,
        "checks_passed": sum(x["status"] == "passed" for x in checks),
        "checks_failed": len(failures),
        "checks_inconclusive": len(inconclusive),
        "critical_failures": failures,
        "inconclusive_checks": inconclusive,
        "checks": checks,
    }


def _json_object(raw: str) -> dict[str, Any] | None:
    if not isinstance(raw, str):
        return None
    start, end = raw.find("{"), raw.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        value = json.loads(raw[start:end + 1])
    except (ValueError, TypeError):
        return None
    return value if isinstance(value, dict) else None


def _safe_gate_items(data: dict[str, Any], key: str, limit: int = 8, max_length: int = 220) -> list[str]:
    values = data.get(key)
    if not isinstance(values, list):
        return []
    return [str(value).strip()[:max_length] for value in values
            if isinstance(value, (str, int, float)) and str(value).strip()][:limit]


def parse_reviewer_gate(raw: str) -> dict[str, Any]:
    """Only a structured, explicit clear verdict with no issues passes."""
    data = _json_object(raw)
    if data is None:
        return {
            "status": "blocked",
            "reason": "Revisor Cético não entregou JSON validável.",
            "issues": [], "verified_facts": [],
        }
    issues = _safe_gate_items(data, "issues")
    verified_facts = _safe_gate_items(data, "verified_facts")
    if (data.get("status") == "clear" and isinstance(data.get("issues"), list) and not data.get("issues")
            and isinstance(data.get("verified_facts"), list)):
        return {
            "status": "clear",
            "reason": "Revisor não identificou erro material ou divergência pendente.",
            "issues": [], "verified_facts": verified_facts,
        }
    return {
        "status": "blocked",
        "reason": "Revisor sinalizou divergência/erro ou não confirmou explicitamente a revisão.",
        "issues": issues, "verified_facts": verified_facts,
    }


def parse_synthesis_gate(raw: str) -> dict[str, Any]:
    """Preserve bounded, structured consensus evidence while blocking unresolved divergence."""
    data = _json_object(raw)
    if data is None:
        return {
            "status": "blocked", "reason": "Síntese não entregou JSON validável.",
            "divergences": [], "convergences": [], "unavailable_agents": [], "limitations": [],
        }
    divergences = _safe_gate_items(data, "divergences")
    convergences = _safe_gate_items(data, "convergences")
    unavailable = _safe_gate_items(data, "unavailable_agents", max_length=100)
    limitations = _safe_gate_items(data, "limitations")
    consistent = (
        data.get("status") == "consistent"
        and isinstance(data.get("divergences"), list) and not data.get("divergences")
        and isinstance(data.get("unavailable_agents"), list) and not data.get("unavailable_agents")
        and isinstance(data.get("convergences"), list)
        and isinstance(data.get("limitations"), list)
    )
    return {
        "status": "clear" if consistent else "blocked",
        "reason": (
            "Síntese confirmou consistência e ausência de agentes indisponíveis."
            if consistent else
            "Síntese identificou divergência ou não confirmou consistência completa."
        ),
        "divergences": divergences,
        "convergences": convergences,
        "unavailable_agents": unavailable,
        "limitations": limitations,
    }
