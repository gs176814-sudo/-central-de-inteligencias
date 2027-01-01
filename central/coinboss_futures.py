"""CoinBoss public cross-venue derivatives candle fallback.

This adapter is used only when Binance USD-M technical candles are unavailable.
It never relabels CoinBoss data as Binance data. CoinBoss documents Binance
USDT-M candles as preferred and OKX swap candles as fallback, but its candle
payload does not expose the venue used for each row.
"""
from __future__ import annotations

import json
import math
import re
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from typing import Any

BASE_URL = "https://www.coinboss.com/api"
COIN_PATTERN = re.compile(r"^[A-Z0-9]{2,20}$")
INTERVAL_SECONDS = {"1h": 3600, "4h": 14400, "1d": 86400}
DEFAULT_INTERVALS = ("1h", "4h", "1d")


class CoinBossDataError(RuntimeError):
    """CoinBoss public derivatives data is unavailable or invalid."""


def _number(value: Any, field: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise CoinBossDataError(f"Campo CoinBoss inválido: {field}.") from exc
    if not math.isfinite(result):
        raise CoinBossDataError(f"Campo CoinBoss não finito: {field}.")
    if positive and result <= 0:
        raise CoinBossDataError(f"Campo CoinBoss deve ser positivo: {field}.")
    if nonnegative and result < 0:
        raise CoinBossDataError(f"Campo CoinBoss não pode ser negativo: {field}.")
    return result


def _fetch_json(coin: str, interval: str, limit: int) -> dict[str, Any]:
    query = urlencode({"coin": coin, "interval": interval, "limit": limit})
    request = Request(
        f"{BASE_URL}/derivatives/kline?{query}",
        headers={"User-Agent": "CentralDeInteligencias/0.4", "Accept": "application/json"},
    )
    try:
        with urlopen(request, timeout=8) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise CoinBossDataError(f"CoinBoss respondeu HTTP {exc.code} no histórico {interval}.") from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise CoinBossDataError(f"Falha de rede ou JSON inválido na CoinBoss ({type(exc).__name__}).") from exc
    if not isinstance(payload, dict) or payload.get("success") is not True:
        code = payload.get("code") if isinstance(payload, dict) else None
        raise CoinBossDataError(f"CoinBoss não confirmou sucesso no histórico {interval} (código {code or 'desconhecido'}).")
    if str(payload.get("coin", "")).upper() != coin or payload.get("interval") != interval:
        raise CoinBossDataError(f"CoinBoss retornou ativo ou timeframe divergente em {interval}.")
    if not isinstance(payload.get("data"), list):
        raise CoinBossDataError(f"CoinBoss não retornou candles em {interval}.")
    return payload


def _rsi(closes: list[float], period: int = 14) -> float | None:
    if len(closes) <= period:
        return None
    changes = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    gains = [max(x, 0.0) for x in changes]
    losses = [max(-x, 0.0) for x in changes]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    for gain, loss in zip(gains[period:], losses[period:]):
        avg_gain = (avg_gain * (period - 1) + gain) / period
        avg_loss = (avg_loss * (period - 1) + loss) / period
    if avg_gain == 0 and avg_loss == 0:
        return 50.0
    if avg_loss == 0:
        return 100.0
    if avg_gain == 0:
        return 0.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


def _summarize(payload: dict[str, Any], coin: str, interval: str) -> dict[str, Any]:
    duration_ms = INTERVAL_SECONDS[interval] * 1000
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    rows: dict[int, dict[str, float | int]] = {}
    for raw in payload["data"]:
        if not isinstance(raw, dict):
            raise CoinBossDataError(f"Candle CoinBoss inválido em {interval}.")
        timestamp = int(_number(raw.get("t"), "candle timestamp", nonnegative=True))
        candle = {
            "open": _number(raw.get("o"), "open", positive=True),
            "high": _number(raw.get("h"), "high", positive=True),
            "low": _number(raw.get("l"), "low", positive=True),
            "close": _number(raw.get("c"), "close", positive=True),
            "volume": _number(raw.get("vol"), "volume", nonnegative=True),
        }
        if candle["low"] > min(candle["open"], candle["close"]) or candle["high"] < max(candle["open"], candle["close"]) or candle["low"] > candle["high"]:
            raise CoinBossDataError(f"OHLC inconsistente no candle CoinBoss {interval}.")
        rows[timestamp] = candle
    closed = [
        {"open_time_ms": timestamp, "close_time_ms": timestamp + duration_ms - 1, **candle}
        for timestamp, candle in sorted(rows.items())
        if timestamp + duration_ms <= now_ms
    ]
    if len(closed) < 51:
        raise CoinBossDataError(f"CoinBoss retornou apenas {len(closed)} candles fechados em {interval}; mínimo 51.")
    latest = closed[-1]
    age_seconds = max(0.0, (now_ms - int(latest["close_time_ms"])) / 1000.0)
    stale_after_seconds = INTERVAL_SECONDS[interval] * 2.5
    closes = [float(row["close"]) for row in closed]
    volumes = [float(row["volume"]) for row in closed]
    sma20 = sum(closes[-20:]) / 20
    sma50 = sum(closes[-50:]) / 50
    average_volume20 = sum(volumes[-20:]) / 20
    true_ranges = []
    for index in range(1, len(closed)):
        current, previous = closed[index], closed[index - 1]
        true_ranges.append(max(
            float(current["high"]) - float(current["low"]),
            abs(float(current["high"]) - float(previous["close"])),
            abs(float(current["low"]) - float(previous["close"])),
        ))
    atr14 = sum(true_ranges[-14:]) / 14 if len(true_ranges) >= 14 else None
    last_close = float(latest["close"])
    bias = "altista" if last_close > sma20 > sma50 else "baixista" if last_close < sma20 < sma50 else "misto/lateral"
    return {
        "status": "available" if age_seconds <= stale_after_seconds else "stale",
        "symbol": coin,
        "interval": interval,
        "source": "CoinBoss public derivatives candles",
        "source_venue": "not_exposed_per_candle",
        "source_policy": "CoinBoss documents Binance USDT-M as preferred source and OKX swap as fallback; this response does not identify the venue per candle.",
        "quote_unit": "USD (CoinBoss documentation: USD/USDT)",
        "volume_unit": "base_asset_units",
        "closed_candles": len(closed),
        "last_closed_at": datetime.fromtimestamp(int(latest["close_time_ms"]) / 1000, timezone.utc).isoformat(),
        "age_seconds": round(age_seconds, 1),
        "stale_after_seconds": stale_after_seconds,
        "last_price": last_close,
        "sma20": round(sma20, 8),
        "sma50": round(sma50, 8),
        "rsi14": round(_rsi(closes, 14), 2) if _rsi(closes, 14) is not None else None,
        "atr14": round(atr14, 8) if atr14 is not None else None,
        "volume": float(latest["volume"]),
        "average_volume20": round(average_volume20, 8),
        "volume_vs_avg20": round(float(latest["volume"]) / average_volume20, 3) if average_volume20 > 0 else None,
        "taker_buy_ratio": None,
        "support_20": min(float(row["low"]) for row in closed[-20:]),
        "resistance_20": max(float(row["high"]) for row in closed[-20:]),
        "bias": bias,
        "limitations": [
            "O candle é agregado pela CoinBoss; a venue subjacente não é identificada por registro na resposta.",
            "A CoinBoss documenta Binance USDT-M como fonte preferencial e OKX swap como fallback quando necessário.",
            "Volume é reportado em unidades do ativo-base; não é volume cotado em USD e não deve ser somado a outras venues.",
            "A API não fornece taker-buy volume neste endpoint; fluxo agressor não foi inferido.",
            "Timeframes gratuitos disponíveis aqui: 1h, 4h e 1d; 15m não é suportado.",
            "Indicadores e extremos são descritivos; não constituem probabilidade calibrada nem sinal isolado.",
        ],
    }


def fetch_coinboss_technical_context(symbol: str, intervals: tuple[str, ...] = DEFAULT_INTERVALS) -> dict[str, Any]:
    """Fetch CoinBoss cross-venue public derivatives candles with explicit provenance."""
    requested = str(symbol or "").strip().upper()
    if not re.fullmatch(r"^[A-Z0-9]{2,20}USDT$", requested):
        raise ValueError("Símbolo CoinBoss deve estar no formato BASEUSDT, por exemplo BTCUSDT.")
    coin = requested[:-4]
    if not COIN_PATTERN.fullmatch(coin):
        raise ValueError("Ativo inválido para a API pública CoinBoss.")
    if not intervals or any(interval not in INTERVAL_SECONDS for interval in intervals):
        raise ValueError("CoinBoss aceita somente 1h, 4h e 1d neste adaptador.")
    timeframes: dict[str, Any] = {}
    errors: list[str] = []
    for interval in intervals:
        try:
            payload = _fetch_json(coin, interval, 200)
            timeframes[interval] = _summarize(payload, coin, interval)
        except CoinBossDataError as exc:
            errors.append(f"{interval}: {str(exc)[:180]}")
    if not timeframes:
        raise CoinBossDataError("Nenhum timeframe CoinBoss retornou dados válidos. " + " | ".join(errors))
    statuses = [item["status"] for item in timeframes.values()]
    overall = "available" if len(timeframes) == len(intervals) and all(x == "available" for x in statuses) else "stale" if all(x == "stale" for x in statuses) else "partial"
    return {
        "status": overall,
        "provider": "CoinBoss",
        "source": "CoinBoss public derivatives candles API",
        "symbol": requested,
        "coin": coin,
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "venue_attribution": "not_exposed_per_candle",
        "timeframes": timeframes,
        "errors": errors,
        "limitations": [
            "Esta é uma fonte alternativa independente da consulta direta à Binance; não substitui nem altera o status da Binance USD-M.",
            "A origem por candle não é exposta; a CoinBoss informa Binance USDT-M preferencial e OKX swap como fallback.",
            "Não há timeframe 15m neste endpoint gratuito.",
            "Não usar candles desta fonte para afirmar preço, volume ou liquidez específicos da Binance.",
            "Execução financeira real permanece desabilitada.",
        ],
        "execution": "disabled",
    }
