"""Read-only market intelligence using Binance public spot candles.

This module never places orders. It reports descriptive indicators, not calibrated
probabilities or investment recommendations.
"""
from __future__ import annotations

import json
import math
import re
import time
from datetime import datetime, timezone
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SUPPORTED_INTERVALS = frozenset({
    "1m", "3m", "5m", "15m", "30m", "1h", "2h", "4h", "6h",
    "8h", "12h", "1d", "3d", "1w", "1M",
})
FIXED_INTERVAL_MILLISECONDS = {
    "1m": 60_000, "3m": 180_000, "5m": 300_000, "15m": 900_000,
    "30m": 1_800_000, "1h": 3_600_000, "2h": 7_200_000,
    "4h": 14_400_000, "6h": 21_600_000, "8h": 28_800_000,
    "12h": 43_200_000, "1d": 86_400_000, "3d": 259_200_000,
    "1w": 604_800_000,
}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")
BINANCE_KLINES_URL = "https://data-api.binance.vision/api/v3/klines"


class MarketDataError(RuntimeError):
    """Market data could not be fetched or validated."""


def validate_request(symbol: str, interval: str, limit: int) -> tuple[str, str, int]:
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.fullmatch(symbol):
        raise ValueError("Símbolo inválido. Use letras e números, por exemplo BTCUSDT.")
    if interval not in SUPPORTED_INTERVALS:
        raise ValueError("Intervalo não suportado.")
    if not 60 <= limit <= 3000:
        raise ValueError("A quantidade de candles deve ficar entre 60 e 3000.")
    return symbol, interval, limit


def evaluate_radar_data_gates(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Approve radar candidates only when candle freshness and Spot book data are verifiable."""
    reasons: list[str] = []
    if snapshot.get("freshness_status") != "fresh":
        freshness_reason = str(snapshot.get("freshness_reason") or "motivo de frescor indisponível")
        reasons.append(f"Candles não frescos: {freshness_reason}.")

    technical = snapshot.get("technical_evidence") or {}
    try:
        technical_sample_size = int(technical.get("sample_size", 0))
    except (TypeError, ValueError, OverflowError):
        technical_sample_size = 0
    technical_valid = (
        technical.get("status") == "validated"
        and technical_sample_size >= 50
        and technical.get("ohlc_validation") == "passed"
        and technical.get("chronological_order") == "strictly_increasing"
        and technical.get("timestamp_validation") == "passed"
    )
    if not technical_valid:
        reasons.append("Evidência técnica ausente, incompleta ou não validada (amostra/OHLC/ordem temporal/timestamps).")
    volume = snapshot.get("volume_evidence") or {}
    volume_status = str(volume.get("status") or "unavailable")
    if volume_status != "available":
        detail = str(volume.get("reason") or "volume comparável indisponível")
        reasons.append(f"Evidência de volume insuficiente: {detail}.")
    indicators = snapshot.get("indicators") or {}
    try:
        average_volume = float(indicators.get("average_volume20"))
    except (TypeError, ValueError):
        average_volume = math.nan
    try:
        latest_volume = float(volume.get("latest_closed_candle_volume"))
    except (TypeError, ValueError):
        latest_volume = math.nan
    volume_valid = (
        volume_status == "available"
        and math.isfinite(average_volume) and average_volume > 0
        and math.isfinite(latest_volume) and latest_volume >= 0
    )
    if not math.isfinite(average_volume) or average_volume <= 0:
        reasons.append("Média dos 20 candles anteriores ausente, inválida ou igual a zero.")
    if not math.isfinite(latest_volume) or latest_volume < 0:
        reasons.append("Volume do último candle fechado ausente, inválido ou negativo.")

    liquidity_status = str(snapshot.get("liquidity_status") or "unavailable")
    liquidity = snapshot.get("liquidity")
    if liquidity_status != "available":
        if liquidity_status == "available_with_reference_gap":
            warnings = snapshot.get("reference_consistency_warnings") or []
            detail = "; ".join(str(item) for item in warnings[:3])
            reasons.append("Livro e candle não passaram na consistência de referência." + (f" {detail}" if detail else ""))
        else:
            reasons.append("Livro público indisponível ou inconsistente.")

    if not isinstance(liquidity, dict):
        reasons.append("Métricas de spread/profundidade ausentes.")
    else:
        numeric_fields = {
            "spread_bps": "spread",
            "mid_price": "preço médio",
            "best_bid": "melhor preço comprador",
            "best_ask": "melhor preço vendedor",
            "bid_depth_quote_1pct": "profundidade compradora",
            "ask_depth_quote_1pct": "profundidade vendedora",
            "depth_imbalance": "desequilíbrio de profundidade",
        }
        parsed: dict[str, float] = {}
        for field, label in numeric_fields.items():
            try:
                value = float(liquidity.get(field))
            except (TypeError, ValueError):
                value = math.nan
            if not math.isfinite(value):
                reasons.append(f"{label.capitalize()} ausente ou não finito.")
            else:
                parsed[field] = value
        if "spread_bps" in parsed and not 0 <= parsed["spread_bps"] <= 1000:
            reasons.append("Spread fora do intervalo válido para a triagem.")
        if "mid_price" in parsed and parsed["mid_price"] <= 0:
            reasons.append("Preço médio do livro inválido.")
        if "best_bid" in parsed and "best_ask" in parsed:
            if parsed["best_bid"] <= 0 or parsed["best_ask"] <= parsed["best_bid"]:
                reasons.append("Melhores preços do livro são inválidos ou cruzados.")
            else:
                expected_mid = (parsed["best_bid"] + parsed["best_ask"]) / 2
                if "mid_price" in parsed and abs(parsed["mid_price"] - expected_mid) / expected_mid > 0.0005:
                    reasons.append("Preço médio não corresponde ao melhor bid/ask.")
                expected_spread = (parsed["best_ask"] - parsed["best_bid"]) / expected_mid * 10000
                if "spread_bps" in parsed and abs(parsed["spread_bps"] - expected_spread) > max(0.05, expected_spread * 0.01):
                    reasons.append("Spread informado não corresponde ao melhor bid/ask.")
        for field, label in (("bid_depth_quote_1pct", "compradora"), ("ask_depth_quote_1pct", "vendedora")):
            if field in parsed and parsed[field] <= 0:
                reasons.append(f"Profundidade {label} insuficiente ou inválida.")
        if "depth_imbalance" in parsed:
            if not -1 <= parsed["depth_imbalance"] <= 1:
                reasons.append("Desequilíbrio de profundidade fora do intervalo [-1, 1].")
            elif all(field in parsed for field in ("bid_depth_quote_1pct", "ask_depth_quote_1pct")):
                total_depth = parsed["bid_depth_quote_1pct"] + parsed["ask_depth_quote_1pct"]
                if total_depth <= 0:
                    reasons.append("Profundidade total ausente ou inválida para conferir o desequilíbrio.")
                else:
                    expected_imbalance = (parsed["bid_depth_quote_1pct"] - parsed["ask_depth_quote_1pct"]) / total_depth
                    if abs(parsed["depth_imbalance"] - expected_imbalance) > 0.02:
                        reasons.append("Desequilíbrio não corresponde à profundidade compradora/vendedora.")
        if liquidity.get("observed_at_source") != "local_receipt_time":
            reasons.append("Origem do timestamp do livro não é verificável.")
        try:
            book_observed_at = datetime.fromisoformat(str(liquidity["observed_at"]).replace("Z", "+00:00"))
            if book_observed_at.tzinfo is None:
                raise ValueError("timestamp sem fuso")
            book_age_seconds = (datetime.now(timezone.utc) - book_observed_at.astimezone(timezone.utc)).total_seconds()
            if book_age_seconds < -5 or book_age_seconds > 30:
                reasons.append("Snapshot do livro fora da janela de frescor de 30 segundos.")
        except (KeyError, TypeError, ValueError, OverflowError):
            reasons.append("Timestamp do snapshot do livro ausente ou inválido.")

    return {
        "status": "approved" if not reasons else "rejected",
        "reasons": reasons,
        "checks": {
            "freshness": snapshot.get("freshness_status") == "fresh",
            "technical_evidence": technical_valid,
            "volume_evidence": volume_valid,
            "liquidity_status": liquidity_status,
            "book_timestamp_verified": isinstance(liquidity, dict)
            and liquidity.get("observed_at_source") == "local_receipt_time",
        },
    }


def _fetch_klines_page(
    symbol: str, interval: str, limit: int, end_time: int | None = None,
) -> list[list]:
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    if end_time is not None:
        params["endTime"] = end_time
    url = BINANCE_KLINES_URL + "?" + urlencode(params)
    request = Request(url, headers={"User-Agent": "CentralDeInteligencias/0.1"})
    try:
        with urlopen(request, timeout=8) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise MarketDataError(
            f"Binance Market Data API respondeu HTTP {exc.code} ao consultar candles."
        ) from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise MarketDataError(
            f"Falha de rede ou resposta inválida ao consultar candles ({type(exc).__name__})."
        ) from exc
    if not isinstance(payload, list):
        raise MarketDataError("A fonte retornou candles em formato inválido.")
    return payload


def fetch_spot_24h_ticker(symbol: str) -> dict[str, Any]:
    """Fetch and validate the public rolling 24h Spot ticker for one symbol."""
    symbol = str(symbol or "").strip().upper()
    if not SYMBOL_PATTERN.fullmatch(symbol):
        raise ValueError("Símbolo inválido. Use letras e números, por exemplo BTCUSDT.")
    url = "https://data-api.binance.vision/api/v3/ticker/24hr?" + urlencode({"symbol": symbol})
    request = Request(url, headers={"User-Agent": "CentralDeInteligencias/0.1"})
    try:
        with urlopen(request, timeout=8) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise MarketDataError(f"Binance Market Data API respondeu HTTP {exc.code} ao consultar ticker 24h.") from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise MarketDataError(f"Falha de rede ou resposta inválida no ticker 24h ({type(exc).__name__}).") from exc
    if isinstance(payload, list):
        payload = next((item for item in payload if isinstance(item, dict) and item.get("symbol") == symbol), None)
    if not isinstance(payload, dict) or payload.get("symbol") != symbol:
        raise MarketDataError("Ticker 24h retornou formato inválido ou símbolo divergente.")

    def number(field: str, *, positive: bool = False, nonnegative: bool = False) -> float:
        try:
            value = float(payload.get(field))
        except (TypeError, ValueError) as exc:
            raise MarketDataError(f"Campo inválido no ticker 24h: {field}.") from exc
        if not math.isfinite(value) or (positive and value <= 0) or (nonnegative and value < 0):
            raise MarketDataError(f"Valor fora do intervalo válido no ticker 24h: {field}.")
        return value

    try:
        open_time_ms = int(payload.get("openTime"))
        close_time_ms = int(payload.get("closeTime"))
        trade_count = int(payload.get("count"))
        if open_time_ms <= 0 or close_time_ms <= 0 or close_time_ms < open_time_ms or trade_count < 0:
            raise ValueError("timestamps/count")
    except (TypeError, ValueError, OverflowError) as exc:
        raise MarketDataError("Timestamp ou contagem inválidos no ticker 24h.") from exc

    price_change_pct = number("priceChangePercent")
    last_price = number("lastPrice", positive=True)
    high_price = number("highPrice", positive=True)
    low_price = number("lowPrice", positive=True)
    volume = number("volume", nonnegative=True)
    quote_volume = number("quoteVolume", nonnegative=True)
    if low_price > high_price:
        raise MarketDataError("Faixa high/low inválida no ticker 24h.")
    bid_price = _optional_ticker_number(payload.get("bidPrice"), positive=True)
    ask_price = _optional_ticker_number(payload.get("askPrice"), positive=True)
    if bid_price is not None and ask_price is not None and ask_price < bid_price:
        raise MarketDataError("Bid/ask cruzado no ticker 24h.")

    now_ms = int(time.time() * 1000)
    if close_time_ms > now_ms + 30_000:
        raise MarketDataError("Ticker 24h contém closeTime no futuro.")
    age_seconds = max(0.0, (now_ms - close_time_ms) / 1000.0)
    freshness_status = "fresh" if age_seconds <= 120 else "stale"
    return {
        "status": "available" if freshness_status == "fresh" else "stale",
        "symbol": symbol,
        "price_change_pct": price_change_pct,
        "last_price": last_price,
        "weighted_avg_price": _optional_ticker_number(payload.get("weightedAvgPrice"), positive=True),
        "high_price": high_price,
        "low_price": low_price,
        "volume_base": volume,
        "quote_volume": quote_volume,
        "trade_count": trade_count,
        "best_bid": bid_price,
        "best_bid_quantity": _optional_ticker_number(payload.get("bidQty"), nonnegative=True),
        "best_ask": ask_price,
        "best_ask_quantity": _optional_ticker_number(payload.get("askQty"), nonnegative=True),
        "open_time": datetime.fromtimestamp(open_time_ms / 1000, timezone.utc).isoformat(),
        "close_time": datetime.fromtimestamp(close_time_ms / 1000, timezone.utc).isoformat(),
        "window_seconds": round((close_time_ms - open_time_ms) / 1000.0, 1),
        "age_seconds": round(age_seconds, 1),
        "freshness_status": freshness_status,
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "limitations": [
            "Ticker 24h é uma janela móvel e não equivale ao volume de um candle específico.",
            "lastPrice/bid/ask são observações mais recentes que o fechamento do último candle; não comparar como preços simultâneos.",
        ],
    }


def _optional_ticker_number(value: Any, *, positive: bool = False, nonnegative: bool = False) -> float | None:
    if value is None:
        return None
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(parsed) or (positive and parsed <= 0) or (nonnegative and parsed < 0):
        return None
    return parsed


def _validate_kline_continuity(candles: list[list], interval: str) -> None:
    expected_ms = FIXED_INTERVAL_MILLISECONDS.get(interval)
    previous_open_time: int | None = None
    for row in candles:
        try:
            open_time = int(row[0])
        except (IndexError, TypeError, ValueError, OverflowError) as exc:
            raise MarketDataError("Histórico contém horário de abertura inválido.") from exc
        if previous_open_time is not None:
            delta = open_time - previous_open_time
            if delta <= 0:
                raise MarketDataError("Histórico contém candles fora de ordem ou duplicados.")
            if expected_ms is not None and delta != expected_ms:
                raise MarketDataError(
                    f"Histórico contém lacuna entre candles {interval}; amostra não é contínua."
                )
        previous_open_time = open_time


def fetch_klines(symbol: str, interval: str = "1h", limit: int = 100) -> list[list]:
    """Fetch closed Spot candles; paginate backward only when more than 999 are requested."""
    symbol, interval, limit = validate_request(symbol, interval, limit)
    now_ms = int(time.time() * 1000)

    if limit <= 999:
        # Request one extra row so removing the still-forming candle does not
        # reduce the requested number of completed candles.
        payload = _fetch_klines_page(symbol, interval, limit + 1)
        try:
            completed = [row for row in payload if int(row[6]) < now_ms]
        except (IndexError, TypeError, ValueError) as exc:
            raise MarketDataError("A fonte retornou candles com horário de fechamento inválido.") from exc
        if len(completed) < limit:
            raise MarketDataError("A fonte retornou candles fechados insuficientes para a análise.")
        completed = completed[-limit:]
        _validate_kline_continuity(completed, interval)
        return completed

    # Binance caps each klines response at 1,000 rows. Walk backward using
    # endTime; de-duplicate by open time and apply one consistent close-time cut.
    collected: dict[int, list] = {}
    end_time: int | None = None
    previous_oldest: int | None = None
    while len(collected) < limit:
        remaining = limit - len(collected)
        page_limit = min(1000, remaining + 1)
        payload = _fetch_klines_page(symbol, interval, page_limit, end_time)
        if not payload:
            break
        try:
            oldest_open_time = int(payload[0][0])
            for row in payload:
                if not isinstance(row, list) or len(row) < 7:
                    raise ValueError("Candle incompleto.")
                open_time = int(row[0])
                close_time = int(row[6])
                if close_time < now_ms:
                    collected[open_time] = row
        except (IndexError, TypeError, ValueError, OverflowError) as exc:
            raise MarketDataError("A fonte retornou candles com timestamps inválidos.") from exc

        if previous_oldest is not None and oldest_open_time >= previous_oldest:
            raise MarketDataError("Paginação histórica sem avanço cronológico; dados duplicados ou inconsistentes.")
        previous_oldest = oldest_open_time
        if len(payload) < page_limit:
            break
        end_time = oldest_open_time - 1

    completed = [collected[key] for key in sorted(collected)]
    if len(completed) < limit:
        raise MarketDataError(
            f"A fonte retornou apenas {len(completed)} candles fechados; {limit} foram solicitados."
        )
    completed = completed[-limit:]
    _validate_kline_continuity(completed, interval)
    return completed


def _sma(values: list[float], period: int) -> float:
    return sum(values[-period:]) / period


def _rsi_components(values: list[float], period: int = 14) -> dict[str, Any]:
    changes = [values[i] - values[i - 1] for i in range(1, len(values))]
    if len(changes) < period:
        raise ValueError(f"RSI requer pelo menos {period + 1} fechamentos.")
    gains = [max(change, 0.0) for change in changes]
    losses = [max(-change, 0.0) for change in changes]
    seed_average_gain = sum(gains[:period]) / period
    seed_average_loss = sum(losses[:period]) / period
    average_gain, average_loss = seed_average_gain, seed_average_loss
    for gain, loss in zip(gains[period:], losses[period:]):
        average_gain = ((average_gain * (period - 1)) + gain) / period
        average_loss = ((average_loss * (period - 1)) + loss) / period
    relative_strength = average_gain / average_loss if average_loss > 0 else None
    if average_loss == 0:
        rsi = 100.0 if average_gain > 0 else 50.0
    else:
        rsi = 100.0 - (100.0 / (1.0 + relative_strength))
    return {
        "changes": changes, "gains": gains, "losses": losses,
        "seed_average_gain": seed_average_gain,
        "seed_average_loss": seed_average_loss,
        "average_gain": average_gain, "average_loss": average_loss,
        "relative_strength": relative_strength, "rsi": rsi,
    }


def _rsi(values: list[float], period: int = 14) -> float:
    return _rsi_components(values, period)["rsi"]


def _analyze_price_action(opens: list[float], highs: list[float], lows: list[float], closes: list[float], volumes: list[float], open_times: list[int], volume_ratio: float | None = None) -> dict[str, Any]:
    """Describe confirmed OHLCV structure; all pattern labels remain hypotheses."""
    radius = 2
    swing_highs, swing_lows = [], []
    for index in range(radius, len(closes) - radius):
        high_window = highs[index-radius:index+radius+1]
        low_window = lows[index-radius:index+radius+1]
        if highs[index] == max(high_window) and high_window.count(highs[index]) == 1:
            swing_highs.append({"index": index, "price": highs[index], "time": open_times[index]})
        if lows[index] == min(low_window) and low_window.count(lows[index]) == 1:
            swing_lows.append({"index": index, "price": lows[index], "time": open_times[index]})
    last_highs, last_lows = swing_highs[-2:], swing_lows[-2:]
    hh = len(last_highs) == 2 and last_highs[-1]["price"] > last_highs[-2]["price"]
    lh = len(last_highs) == 2 and last_highs[-1]["price"] < last_highs[-2]["price"]
    hl = len(last_lows) == 2 and last_lows[-1]["price"] > last_lows[-2]["price"]
    ll = len(last_lows) == 2 and last_lows[-1]["price"] < last_lows[-2]["price"]
    if hh and hl: structure, reason = "altista", "Últimos pivôs confirmados formam topos e fundos ascendentes."
    elif lh and ll: structure, reason = "baixista", "Últimos pivôs confirmados formam topos e fundos descendentes."
    elif len(last_highs) == 2 and len(last_lows) == 2: structure, reason = "lateral_ou_transicao", "Topos e fundos não confirmam sequência direcional consistente."
    else: structure, reason = "inconclusiva", "Histórico insuficiente de pivôs confirmados."
    prior_high, prior_low = max(highs[-21:-1]), min(lows[-21:-1])
    breakout = "fechamento_acima_da_maxima_anterior" if closes[-1] > prior_high else ("fechamento_abaixo_da_minima_anterior" if closes[-1] < prior_low else "sem_rompimento_confirmado_no_fechamento")
    candle_range = max(highs[-1] - lows[-1], 1e-12)
    body = abs(closes[-1] - opens[-1])
    upper, lower = highs[-1] - max(opens[-1], closes[-1]), min(opens[-1], closes[-1]) - lows[-1]
    if body / candle_range <= 0.10: candle_read = "corpo_muito_pequeno_indecisao"
    elif lower / candle_range >= 0.60 and closes[-1] >= opens[-1]: candle_read = "rejeicao_inferior_hipotese"
    elif upper / candle_range >= 0.60 and closes[-1] <= opens[-1]: candle_read = "rejeicao_superior_hipotese"
    elif closes[-1] > opens[-1] and body / candle_range >= 0.65: candle_read = "candle_de_forca_compradora"
    elif closes[-1] < opens[-1] and body / candle_range >= 0.65: candle_read = "candle_de_forca_vendedora"
    else: candle_read = "candle_sem_padrao_isolado_relevante"
    recent_range = max(highs[-10:]) - min(lows[-10:])
    baseline_range = max(highs[-30:]) - min(lows[-30:])
    compression = recent_range / baseline_range if baseline_range > 0 else None
    volatility = "compressao_relativa" if compression is not None and compression <= 0.35 else ("expansao_ou_amplitude_ampla" if compression is not None and compression >= 0.80 else "sem_compressao_clara")
    return {"method": "Pivôs locais com 2 candles de confirmação; rompimento exige fechamento além dos 20 candles anteriores; candle classificado por proporção de corpo e pavios.",
        "structure": structure, "structure_reason": reason, "swing_highs": last_highs, "swing_lows": last_lows,
        "higher_highs": hh, "higher_lows": hl, "lower_highs": lh, "lower_lows": ll, "breakout": breakout,
        "breakout_volume_ratio_vs_prior20": round(volume_ratio, 4) if breakout != "sem_rompimento_confirmado_no_fechamento" and volume_ratio is not None else None,
        "breakout_volume_expansion_1_5x": (
            None if breakout == "sem_rompimento_confirmado_no_fechamento" or volume_ratio is None
            else volume_ratio >= 1.5
        ),
        "breakout_volume_threshold_note": "1,5x da média dos 20 candles anteriores é uma heurística descritiva, não uma regra universal nem confirmação autônoma.",
        "last_candle_read": candle_read, "last_candle_body_ratio": round(body/candle_range, 4),
        "last_candle_upper_wick_ratio": round(upper/candle_range, 4), "last_candle_lower_wick_ratio": round(lower/candle_range, 4),
        "range_compression_ratio_10_vs_30": round(compression, 4) if compression is not None else None,
        "volatility_state": volatility, "classification_warning": "Leitura algorítmica descritiva; pivôs dependem de candles posteriores e padrões não são sinais autônomos."}

def analyze_klines(symbol: str, interval: str, candles: list[list]) -> dict:
    if interval not in SUPPORTED_INTERVALS:
        raise ValueError("Intervalo não suportado para análise técnica.")
    if len(candles) < 50:
        raise ValueError("São necessários pelo menos 50 candles.")
    try:
        opens = [float(row[1]) for row in candles]
        highs = [float(row[2]) for row in candles]
        lows = [float(row[3]) for row in candles]
        closes = [float(row[4]) for row in candles]
        volumes = [float(row[5]) for row in candles]
        quote_volumes = [float(row[7]) if len(row) > 7 and row[7] not in (None, "") else None for row in candles]
        trade_counts = [int(row[8]) if len(row) > 8 and row[8] not in (None, "") else None for row in candles]
        taker_buy_quote_volumes = [float(row[10]) if len(row) > 10 and row[10] not in (None, "") else None for row in candles]
        open_times = [int(row[0]) for row in candles]
        close_times = [int(row[6]) for row in candles]
        opened_at = open_times[-1]
        closed_at = close_times[-1]
    except (IndexError, TypeError, ValueError) as exc:
        raise ValueError("Formato de candles inválido.") from exc
    prices = opens + highs + lows + closes
    if (any(not math.isfinite(value) or value <= 0 for value in prices)
            or any(not math.isfinite(value) or value < 0 for value in volumes)):
        raise ValueError("A fonte retornou valores de mercado inválidos.")
    for quote_volume, trade_count, taker_buy_quote in zip(quote_volumes, trade_counts, taker_buy_quote_volumes):
        if quote_volume is not None and (not math.isfinite(quote_volume) or quote_volume < 0):
            raise ValueError("A fonte retornou volume financeiro inválido.")
        if trade_count is not None and trade_count < 0:
            raise ValueError("A fonte retornou contagem de negócios inválida.")
        if taker_buy_quote is not None and (not math.isfinite(taker_buy_quote) or taker_buy_quote < 0):
            raise ValueError("A fonte retornou volume comprador agressor inválido.")
        if quote_volume is not None and taker_buy_quote is not None and taker_buy_quote > quote_volume + max(1e-8, quote_volume * 1e-8):
            raise ValueError("Volume comprador agressor excede o volume financeiro total.")
    if any(low > min(open_, close) or high < max(open_, close) or low > high
           for open_, high, low, close in zip(opens, highs, lows, closes)):
        raise ValueError("A fonte retornou candles com OHLC inconsistente.")
    if any(open_times[i] >= open_times[i + 1] for i in range(len(open_times) - 1)):
        raise ValueError("Candles devem estar em ordem cronológica estrita.")
    if any(close_time <= open_time for open_time, close_time in zip(open_times, close_times)):
        raise ValueError("Candles contêm horários de abertura/fechamento inválidos.")
    if any(close_times[i] >= open_times[i + 1] for i in range(len(open_times) - 1)):
        raise ValueError("Janelas de candles sobrepostas ou horários de fechamento inconsistentes.")
    if any(close_times[i] >= close_times[i + 1] for i in range(len(close_times) - 1)):
        raise ValueError("Horários de fechamento dos candles não são crescentes.")

    expected_interval_ms = FIXED_INTERVAL_MILLISECONDS.get(interval)
    if expected_interval_ms and any(
        close_time - open_time != expected_interval_ms - 1
        for open_time, close_time in zip(open_times, close_times)
    ):
        raise ValueError("Duração de candle não corresponde ao intervalo solicitado.")
    candle_gaps = []
    if expected_interval_ms:
        for index in range(1, len(open_times)):
            actual_delta = open_times[index] - open_times[index - 1]
            if actual_delta > expected_interval_ms:
                candle_gaps.append({
                    "after_candle_index": index - 1,
                    "missing_interval_estimate": max(0, actual_delta // expected_interval_ms - 1),
                    "gap_milliseconds": actual_delta - expected_interval_ms,
                })
    continuity_status = (
        "not_assessed_calendar_interval" if interval == "1M"
        else "gaps_detected" if candle_gaps else "continuous"
    )

    price = closes[-1]
    sma20 = _sma(closes, 20)
    sma50 = _sma(closes, 50)
    rsi_audit = _rsi_components(closes, 14)
    rsi14 = rsi_audit["rsi"]
    recent_high = max(highs[-20:])
    recent_low = min(lows[-20:])
    # Compare the latest closed candle with the 20 preceding candles; exclude
    # the current candle from its own baseline to avoid diluting volume spikes.
    # Preserve raw precision for small-volume instruments; round only display ratios.
    average_volume20 = _sma(volumes[:-1], 20)
    average_volume5 = _sma(volumes[-5:], 5)
    volume_ratio = volumes[-1] / average_volume20 if average_volume20 > 0 else None
    volume_sma5_vs_avg20 = average_volume5 / average_volume20 if average_volume20 > 0 else None
    volume_evidence_status = "available" if average_volume20 > 0 else "unavailable"
    volume_evidence_reason = None if volume_evidence_status == "available" else "Média de volume dos 20 candles anteriores é zero; não há base comparável."

    # Binance kline optional fields: quote volume, trade count and taker-buy
    # base/quote volume. MT5/manual adapters may not provide meaningful values.
    quote_volumes = []
    trade_counts = []
    taker_buy_base = []
    taker_buy_quote = []
    optional_volume_fields_valid = len(candles) > 0 and all(len(row) > 10 for row in candles)
    if optional_volume_fields_valid:
        try:
            quote_volumes = [float(row[7]) for row in candles]
            trade_counts = [float(row[8]) for row in candles]
            taker_buy_base = [float(row[9]) for row in candles]
            taker_buy_quote = [float(row[10]) for row in candles]
            optional_values = quote_volumes + trade_counts + taker_buy_base + taker_buy_quote
            if any(not math.isfinite(value) or value < 0 for value in optional_values):
                raise ValueError("Campos auxiliares de volume inválidos.")
        except (TypeError, ValueError, IndexError) as exc:
            raise ValueError("A fonte retornou campos auxiliares de volume inválidos.") from exc
    has_quote_volume = bool(quote_volumes) and sum(quote_volumes[-20:]) > 0
    has_trade_count = bool(trade_counts) and sum(trade_counts[-20:]) > 0
    taker_total = sum(taker_buy_base[-20:]) if taker_buy_base else 0.0
    base_total = sum(volumes[-20:])
    taker_buy_ratio = (
        taker_total / base_total
        if has_trade_count and base_total > 0 and 0 <= taker_total <= base_total * 1.000001
        else None
    )
    quote_taker_total = sum(taker_buy_quote[-20:]) if taker_buy_quote else 0.0
    quote_total = sum(quote_volumes[-20:]) if quote_volumes else 0.0
    taker_buy_quote_ratio = (
        quote_taker_total / quote_total
        if has_quote_volume and has_trade_count and quote_total > 0 and 0 <= quote_taker_total <= quote_total * 1.000001
        else None
    )
    latest_trade_count = trade_counts[-1] if has_trade_count else None
    latest_quote_volume = quote_volumes[-1] if has_quote_volume else None
    latest_taker_buy_quote = taker_buy_quote[-1] if has_quote_volume and has_trade_count else None
    has_exchange_trade_evidence = (
        latest_trade_count is not None and latest_trade_count > 0
        and latest_quote_volume is not None and latest_quote_volume > 0
        and latest_taker_buy_quote is not None
        and 0 <= latest_taker_buy_quote <= latest_quote_volume * 1.000001
    )
    latest_taker_buy_ratio = (
        latest_taker_buy_quote / latest_quote_volume
        if has_exchange_trade_evidence else None
    )
    price_action = _analyze_price_action(opens, highs, lows, closes, volumes, open_times, volume_ratio)

    if price > sma20 > sma50 and 50 <= rsi14 < 70:
        bias = "altista"
        rationale = "Preço acima das médias de 20 e 50 períodos, com RSI em faixa positiva."
    elif price < sma20 < sma50 and 30 < rsi14 <= 50:
        bias = "baixista"
        rationale = "Preço abaixo das médias de 20 e 50 períodos, com RSI em faixa negativa."
    else:
        bias = "neutro"
        rationale = "Os critérios simples de tendência não estão alinhados; aguardar confirmação."

    return {
        "symbol": symbol,
        "market": "Binance Spot",
        "interval": interval,
        "source": "Binance public market-data API",
        "volume_source": "Binance Spot base-asset volume",
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "last_candle_open_time": datetime.fromtimestamp(opened_at / 1000, timezone.utc).isoformat(),
        "last_candle_close_time": datetime.fromtimestamp(closed_at / 1000, timezone.utc).isoformat(),
        "price": price,
        "volume": volumes[-1],
        "volume_source_semantics": "exchange_trade_volume" if has_exchange_trade_evidence else "source_reported_volume",
        "quote_volume": latest_quote_volume if has_exchange_trade_evidence else None,
        "trade_count": latest_trade_count if has_exchange_trade_evidence else None,
        "taker_buy_quote_volume": latest_taker_buy_quote if has_exchange_trade_evidence else None,
        "taker_buy_quote_ratio_pct": round(latest_taker_buy_ratio * 100, 2) if latest_taker_buy_ratio is not None else None,
        "calculation_audit": {
            "candle_count": len(candles),
            "sma20_close_values": closes[-20:],
            "sma50_close_values": closes[-50:],
            "rsi14_close_values": closes,
            "rsi14_changes": [round(x, 12) for x in rsi_audit["changes"]],
            "rsi14_gains": [round(x, 12) for x in rsi_audit["gains"]],
            "rsi14_losses": [round(x, 12) for x in rsi_audit["losses"]],
            "rsi14_seed_average_gain": round(rsi_audit["seed_average_gain"], 12),
            "rsi14_seed_average_loss": round(rsi_audit["seed_average_loss"], 12),
            "rsi14_average_gain": round(rsi_audit["average_gain"], 12),
            "rsi14_average_loss": round(rsi_audit["average_loss"], 12),
            "rsi14_relative_strength": (
                round(rsi_audit["relative_strength"], 12)
                if rsi_audit["relative_strength"] is not None else None
            ),
            "levels_20_high_values": highs[-20:],
            "levels_20_low_values": lows[-20:],
            "volume_reference_values_previous_20": volumes[-21:-1],
            "volume_reference_average_previous_20": round(average_volume20, 12),
            "volume_latest_closed_candle": volumes[-1],
            "volume_20_values": volumes[-20:],
            "latest_trade_count": latest_trade_count,
            "latest_quote_volume": latest_quote_volume if has_exchange_trade_evidence else None,
            "latest_taker_buy_quote_volume": latest_taker_buy_quote if has_exchange_trade_evidence else None,
            "latest_taker_buy_ratio": round(latest_taker_buy_ratio, 12) if latest_taker_buy_ratio is not None else None,
            "latest_taker_buy_ratio_pct": round(latest_taker_buy_ratio * 100, 2) if latest_taker_buy_ratio is not None else None,
            "has_exchange_trade_evidence": has_exchange_trade_evidence,
            "average_previous_20_volume": round(average_volume20, 12),
            "quote_volume_20_values": quote_volumes[-20:] if has_quote_volume else None,
            "trade_count_20_values": trade_counts[-20:] if has_trade_count else None,
            "taker_buy_base_20_values": taker_buy_base[-20:] if taker_buy_ratio is not None else None,
            "method": "SMA: média aritmética dos fechamentos; RSI14: suavização de Wilder, inicializada pela média simples dos primeiros 14 retornos e atualizada recursivamente; níveis: máxima/mínima dos últimos 20 candles; volume relativo: último candle dividido pela média dos 20 candles anteriores (exclui o candle atual).",
            "rsi14_formula": "Seed: média dos ganhos/perdas dos primeiros 14 retornos. Depois, média_Wilder_t = (média_Wilder_(t-1) * 13 + valor_t) / 14. RSI = 100 - 100/(1 + RS), RS = média_Wilder_ganhos / média_Wilder_perdas. Os vetores completos e as médias iniciais/finais permitem reproduzir o cálculo."
        },
        "indicators": {
            "sma20": round(sma20, 8),
            "sma50": round(sma50, 8),
            "rsi14": round(rsi14, 2),
            "volume_vs_avg20": round(volume_ratio, 2) if volume_ratio is not None else None,
            "volume_sma5_vs_avg20": round(volume_sma5_vs_avg20, 2) if volume_sma5_vs_avg20 is not None else None,
            "average_volume20": average_volume20,
            "average_volume5": average_volume5,
            "quote_volume_20_sum": round(sum(quote_volumes[-20:]), 8) if has_quote_volume else None,
            "trade_count_20_sum": int(sum(trade_counts[-20:])) if has_trade_count else None,
            "taker_buy_ratio_20": round(taker_buy_ratio, 4) if taker_buy_ratio is not None else None,
            "taker_buy_quote_ratio_20": round(taker_buy_quote_ratio, 4) if taker_buy_quote_ratio is not None else None,
        },
        "volume_evidence": {
            "status": volume_evidence_status,
            "reason": volume_evidence_reason,
            "volume_type": "source_reported",
            "latest_closed_candle_volume": volumes[-1],
            "average_previous_20_candles": average_volume20,
            "latest_vs_previous_20_ratio": round(volume_ratio, 4) if volume_ratio is not None else None,
            "recent_5_vs_previous_20_ratio": round(volume_sma5_vs_avg20, 4) if volume_sma5_vs_avg20 is not None else None,
            "quote_volume_available": has_quote_volume,
            "trade_count_available": has_trade_count,
            "taker_buy_ratio_available": taker_buy_ratio is not None,
            "taker_buy_quote_ratio_available": taker_buy_quote_ratio is not None,
            "taker_buy_ratio_method": "Soma taker-buy base volume / soma base volume dos últimos 20 candles; indisponível quando a fonte não fornece campos válidos.",
            "taker_buy_quote_ratio_method": "Soma taker-buy quote volume / soma quote volume dos últimos 20 candles; indisponível quando a fonte não fornece campos válidos.",
            "limitations": [
                "Volume reportado não é, por si só, prova de fluxo institucional ou direção futura.",
                "Tick volume de corretoras não equivale necessariamente a volume negociado em bolsa.",
                "Desequilíbrio de profundidade do livro é liquidez passiva e não substitui volume executado.",
            ],
        },
        "technical_evidence": {
            "status": "validated",
            "sample_size": len(candles),
            "ohlc_validation": "passed",
            "chronological_order": "strictly_increasing",
            "timestamp_validation": "passed",
            "continuity_status": continuity_status,
            "gap_count": len(candle_gaps),
            "gaps": candle_gaps[:20],
            "indicator_methods": {
                "sma20_sma50": "Média aritmética dos fechamentos dos respectivos períodos.",
                "rsi14": "Suavização de Wilder com seed de média simples dos primeiros 14 retornos.",
                "support_resistance": "Máxima e mínima observadas nos últimos 20 candles.",
                "price_action": "Pivôs locais confirmados por dois candles de cada lado; rompimento exige fechamento.",
            },
            "limitations": [
                "A validação OHLC não comprova integridade independente da fonte.",
                "Lacunas temporais são reportadas, mas podem refletir sessões/pausas do mercado e exigem interpretação conforme o instrumento.",
            ],
        },
        "levels": {
            "resistance_20": recent_high,
            "support_20": recent_low,
        },
        "price_action": price_action,
        "chart_candles": [
            {"time": open_times[index] // 1000, "open": opens[index], "high": highs[index], "low": lows[index], "close": closes[index], "volume": volumes[index]}
            for index in range(max(0, len(candles) - 80), len(candles))
        ],
        "bias": bias,
        "rationale": rationale,
        "limitations": [
            "Análise técnica descritiva; não é recomendação nem probabilidade calibrada.",
            "Suportes e resistências são máximas e mínimas observadas nos últimos 20 candles.",
            "Não considera notícias, macroeconomia, taxas, slippage ou perfil de risco.",
            "Somente dados públicos Spot; nenhuma ordem é enviada.",
        ],
    }


BINANCE_DEPTH_URL = "https://data-api.binance.vision/api/v3/depth"


def fetch_order_book(symbol: str, limit: int = 100) -> dict:
    """Fetch a public Spot order-book snapshot; never submits or signs orders."""
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.fullmatch(symbol):
        raise ValueError("Símbolo inválido para consultar o livro de ofertas.")
    if limit not in {5, 10, 20, 50, 100, 500, 1000}:
        raise ValueError("Limite inválido para o livro de ofertas.")
    url = BINANCE_DEPTH_URL + "?" + urlencode({"symbol": symbol, "limit": limit})
    request = Request(url, headers={"User-Agent": "CentralDeInteligencias/0.1"})
    try:
        with urlopen(request, timeout=8) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise MarketDataError(
            f"Binance Market Data API respondeu HTTP {exc.code} ao consultar o livro de ofertas."
        ) from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise MarketDataError(
            f"Falha de rede ou resposta inválida ao consultar o livro de ofertas ({type(exc).__name__})."
        ) from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("bids"), list) or not isinstance(payload.get("asks"), list):
        raise MarketDataError("A Binance retornou um livro de ofertas em formato inválido.")
    payload["requested_limit"] = limit
    payload["snapshot_id"] = payload.get("lastUpdateId")
    return payload


def analyze_order_book(order_book: dict) -> dict:
    """Summarize spread and quote depth within 1% of mid-price."""
    try:
        bids = [(float(row[0]), float(row[1])) for row in order_book["bids"]]
        asks = [(float(row[0]), float(row[1])) for row in order_book["asks"]]
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise ValueError("Formato do livro de ofertas inválido.") from exc
    if not bids or not asks or any(
        not math.isfinite(p) or not math.isfinite(q) or p <= 0 or q <= 0
        for p, q in bids + asks
    ):
        raise ValueError("Livro de ofertas sem níveis válidos.")
    if any(bids[index][0] <= bids[index + 1][0] for index in range(len(bids) - 1)):
        raise ValueError("Níveis compradores fora de ordem ou com preços duplicados.")
    if any(asks[index][0] >= asks[index + 1][0] for index in range(len(asks) - 1)):
        raise ValueError("Níveis vendedores fora de ordem ou com preços duplicados.")
    best_bid = bids[0][0]
    best_ask = asks[0][0]
    if best_bid >= best_ask:
        raise ValueError("Livro de ofertas cruzado ou inconsistente.")
    mid = (best_bid + best_ask) / 2
    spread = best_ask - best_bid
    bid_depth_levels_01 = [(price, qty) for price, qty in bids if price >= mid * 0.999]
    ask_depth_levels_01 = [(price, qty) for price, qty in asks if price <= mid * 1.001]
    bid_depth_levels_05 = [(price, qty) for price, qty in bids if price >= mid * 0.995]
    ask_depth_levels_05 = [(price, qty) for price, qty in asks if price <= mid * 1.005]
    bid_depth_levels = [(price, qty) for price, qty in bids if price >= mid * 0.99]
    ask_depth_levels = [(price, qty) for price, qty in asks if price <= mid * 1.01]
    bid_depth_01 = sum(price * qty for price, qty in bid_depth_levels_01)
    ask_depth_01 = sum(price * qty for price, qty in ask_depth_levels_01)
    bid_depth_05 = sum(price * qty for price, qty in bid_depth_levels_05)
    ask_depth_05 = sum(price * qty for price, qty in ask_depth_levels_05)
    bid_depth = sum(price * qty for price, qty in bid_depth_levels)
    ask_depth = sum(price * qty for price, qty in ask_depth_levels)
    total_depth = bid_depth + ask_depth
    best_bid_qty = bids[0][1]
    best_ask_qty = asks[0][1]
    top_qty = best_bid_qty + best_ask_qty
    microprice = ((best_ask * best_bid_qty) + (best_bid * best_ask_qty)) / top_qty
    imbalance = (bid_depth - ask_depth) / total_depth if total_depth else 0.0
    if imbalance >= 0.10:
        side_bias = "maior profundidade compradora"
    elif imbalance <= -0.10:
        side_bias = "maior profundidade vendedora"
    else:
        side_bias = "profundidade relativamente equilibrada"
    return {
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "observed_at_source": "local_receipt_time",
        "best_bid": best_bid,
        "best_ask": best_ask,
        "best_bid_quantity": best_bid_qty,
        "best_ask_quantity": best_ask_qty,
        "mid_price": mid,
        "microprice": round(microprice, 12),
        "microprice_deviation_bps": round((microprice - mid) / mid * 10000, 4),
        "snapshot_id": order_book.get("snapshot_id", order_book.get("lastUpdateId")),
        "requested_limit": order_book.get("requested_limit"),
        "bid_levels_received": len(bids),
        "ask_levels_received": len(asks),
        "bid_levels_within_1pct": len(bid_depth_levels),
        "ask_levels_within_1pct": len(ask_depth_levels),
        "spread_absolute": spread,
        "spread_pct": round(spread / mid * 100.0, 6),
        "spread_bps": round(spread / mid * 10000, 4),
        "bid_depth_quote_0_1pct": round(bid_depth_01, 8),
        "ask_depth_quote_0_1pct": round(ask_depth_01, 8),
        "bid_depth_quote_0_5pct": round(bid_depth_05, 8),
        "ask_depth_quote_0_5pct": round(ask_depth_05, 8),
        "bid_levels_within_0_1pct": len(bid_depth_levels_01),
        "ask_levels_within_0_1pct": len(ask_depth_levels_01),
        "bid_levels_within_0_5pct": len(bid_depth_levels_05),
        "ask_levels_within_0_5pct": len(ask_depth_levels_05),
        "spread_calculation": "(best_ask - best_bid) / mid_price; reportado em percentual e basis points (bps).",
        "bid_depth_quote_1pct": round(bid_depth, 8),
        "ask_depth_quote_1pct": round(ask_depth, 8),
        "depth_imbalance": round(imbalance, 4),
        "depth_side_bias": side_bias,
        "method": "Valor nocional (preço × quantidade) até 1% do preço médio; microprice pondera o melhor bid/ask pelas quantidades no topo.",
        "depth_calculation": "bid_depth = soma(preço × quantidade) dos bids com preço >= mid * 0.99; ask_depth = soma(preço × quantidade) dos asks com preço <= mid * 1.01; imbalance = (bid_depth - ask_depth) / (bid_depth + ask_depth). Microprice = (best_ask × best_bid_qty + best_bid × best_ask_qty) / (best_bid_qty + best_ask_qty).",
        "limitations": [
            "É uma fotografia momentânea do livro; ordens podem ser canceladas ou alteradas.",
            "Profundidade exibida não garante execução; não inclui impacto real, fila ou slippage.",
            "O snapshot contém apenas os níveis recebidos da API (limite solicitado); não representa necessariamente todo o livro.",
            "Microprice é uma métrica instantânea do topo do livro, não fluxo executado nem sinal direcional calibrado.",
        ],
    }
