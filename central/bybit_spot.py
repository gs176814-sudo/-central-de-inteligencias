"""Public, read-only Bybit Spot market data adapter (V5)."""
from __future__ import annotations

import json
import math
import re
from datetime import datetime, timezone
from threading import Lock
from time import monotonic
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE_URL = "https://api.bybit.com"
USER_AGENT = "CentralDeInteligencias/0.3"
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")
INTERVALS = {
    "1m": ("1", 60), "3m": ("3", 180), "5m": ("5", 300),
    "15m": ("15", 900), "30m": ("30", 1800), "1h": ("60", 3600),
    "2h": ("120", 7200), "4h": ("240", 14400), "6h": ("360", 21600),
    "12h": ("720", 43200), "1d": ("D", 86400), "1w": ("W", 604800),
}
MAX_HISTORY_CANDLES = 3000
_lock = Lock()
_last_request_at = 0.0
_MIN_REQUEST_INTERVAL = 0.10


class BybitDataError(RuntimeError):
    """Bybit public market data is unavailable or inconsistent."""


def _validate_symbol(symbol: str) -> str:
    value = str(symbol or "").strip().upper()
    if not SYMBOL_PATTERN.fullmatch(value):
        raise ValueError("Símbolo Bybit inválido. Use a notação Spot, por exemplo BTCUSDT.")
    return value


def _number(value: Any, field: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise BybitDataError(f"Campo numérico Bybit inválido: {field}.") from exc
    if not math.isfinite(number) or (positive and number <= 0) or (nonnegative and number < 0):
        raise BybitDataError(f"Campo numérico Bybit fora do intervalo: {field}.")
    return number


def _fetch_json(path: str, params: dict[str, Any]) -> dict[str, Any]:
    global _last_request_at
    with _lock:
        delay = _MIN_REQUEST_INTERVAL - (monotonic() - _last_request_at)
        if delay > 0:
            from time import sleep
            sleep(delay)
        _last_request_at = monotonic()
    query = urlencode({key: value for key, value in params.items() if value is not None})
    request = Request(
        BASE_URL + path + "?" + query,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    try:
        with urlopen(request, timeout=6) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise BybitDataError(f"Bybit Market API respondeu HTTP {exc.code}.") from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise BybitDataError(f"Falha de rede ou resposta inválida da Bybit ({type(exc).__name__}).") from exc
    if not isinstance(payload, dict) or payload.get("retCode") != 0:
        code = payload.get("retCode") if isinstance(payload, dict) else "invalid"
        raise BybitDataError(f"Bybit retornou retCode {code}.")
    result = payload.get("result")
    if not isinstance(result, dict):
        raise BybitDataError("Resposta Bybit sem objeto result.")
    return result


def _parse_ticker(result: dict[str, Any], symbol: str) -> dict[str, Any]:
    rows = result.get("list")
    if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict):
        raise BybitDataError("Ticker Bybit ausente ou ambíguo para o símbolo.")
    row = rows[0]
    if str(row.get("symbol", "")).upper() != symbol:
        raise BybitDataError("Ticker Bybit retornou símbolo diferente do solicitado.")
    last = _number(row.get("lastPrice"), "lastPrice", positive=True)
    bid = _number(row.get("bid1Price"), "bid1Price", positive=True)
    ask = _number(row.get("ask1Price"), "ask1Price", positive=True)
    if bid >= ask:
        raise BybitDataError("Ticker Bybit com bid/ask cruzado.")
    change_fraction = _number(row.get("price24hPcnt", "0"), "price24hPcnt")
    return {
        "status": "available", "venue": "bybit", "symbol": symbol,
        "last_price": last, "best_bid": bid, "best_ask": ask,
        "spread_bps": round((ask - bid) / ((ask + bid) / 2) * 10000, 4),
        "volume_24h_base": _number(row.get("volume24h", "0"), "volume24h", nonnegative=True),
        "volume_24h_quote": _number(row.get("turnover24h", "0"), "turnover24h", nonnegative=True),
        "high_24h": _number(row.get("highPrice24h"), "highPrice24h", positive=True),
        "low_24h": _number(row.get("lowPrice24h"), "lowPrice24h", positive=True),
        "price_change_24h_pct": round(change_fraction * 100, 6),
        "volume_semantics": "Bybit reported Spot base and quote turnover over rolling 24h",
    }


def _parse_order_book(result: dict[str, Any], symbol: str) -> dict[str, Any]:
    if str(result.get("s", "")).upper() != symbol:
        raise BybitDataError("Livro Bybit retornou símbolo diferente do solicitado.")
    bids_raw, asks_raw = result.get("b"), result.get("a")
    if not isinstance(bids_raw, list) or not isinstance(asks_raw, list) or not bids_raw or not asks_raw:
        raise BybitDataError("Livro Bybit vazio ou inválido.")
    bids, asks = [], []
    for side, target in ((bids_raw, bids), (asks_raw, asks)):
        for row in side[:20]:
            if not isinstance(row, (list, tuple)) or len(row) < 2:
                raise BybitDataError("Nível do livro Bybit incompleto.")
            price = _number(row[0], "orderbook.price", positive=True)
            size = _number(row[1], "orderbook.size", nonnegative=True)
            target.append((price, size))
    if any(bids[i][0] < bids[i + 1][0] for i in range(len(bids) - 1)):
        raise BybitDataError("Lado bid do livro Bybit não está em ordem decrescente.")
    if any(asks[i][0] > asks[i + 1][0] for i in range(len(asks) - 1)):
        raise BybitDataError("Lado ask do livro Bybit não está em ordem crescente.")
    best_bid, best_ask = bids[0][0], asks[0][0]
    if best_bid >= best_ask:
        raise BybitDataError("Livro Bybit cruzado.")
    mid = (best_bid + best_ask) / 2
    lower, upper = mid * 0.99, mid * 1.01
    bid_depth = sum(price * size for price, size in bids if price >= lower)
    ask_depth = sum(price * size for price, size in asks if price <= upper)
    total = bid_depth + ask_depth
    ts = result.get("ts")
    cts = result.get("cts")
    return {
        "status": "available", "venue": "bybit", "symbol": symbol,
        "best_bid": best_bid, "best_ask": best_ask, "mid_price": mid,
        "spread_bps": round((best_ask - best_bid) / mid * 10000, 4),
        "bid_depth_quote_1pct": round(bid_depth, 8),
        "ask_depth_quote_1pct": round(ask_depth, 8),
        "depth_imbalance_1pct": round((bid_depth - ask_depth) / total, 8) if total > 0 else None,
        "levels_received": min(len(bids), len(asks)),
        "exchange_timestamp_ms": int(ts) if ts is not None else None,
        "matching_engine_timestamp_ms": int(cts) if cts is not None else None,
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "observed_at_source": "local_response_receipt_time",
    }


def fetch_spot_context(symbol: str) -> dict[str, Any]:
    """Fetch Bybit public Spot ticker and order book without authentication."""
    symbol = _validate_symbol(symbol)
    ticker = book = None
    errors: list[str] = []
    try:
        ticker = _parse_ticker(_fetch_json("/v5/market/tickers", {"category": "spot", "symbol": symbol}), symbol)
    except (BybitDataError, ValueError) as exc:
        errors.append("ticker: " + str(exc)[:180])
    try:
        raw_book = _fetch_json("/v5/market/orderbook", {"category": "spot", "symbol": symbol, "limit": 20})
        book = _parse_order_book(raw_book, symbol)
    except (BybitDataError, ValueError) as exc:
        errors.append("order_book: " + str(exc)[:180])
    if ticker is None and book is None:
        raise BybitDataError("Feeds públicos Bybit indisponíveis. " + " ".join(errors))
    observed = datetime.now(timezone.utc).isoformat()
    return {
        "status": "available" if ticker and book else "partial",
        "venue": "bybit", "market": "Bybit Spot", "symbol": symbol,
        "ticker_24h": ticker, "order_book": book,
        "source": "Bybit V5 public Spot Market API",
        "observed_at": observed, "execution": "disabled",
        "limitations": [
            "Dados públicos Spot read-only; sem conta, saldo, margem ou ordens.",
            "Volume 24h é volume base e turnover quote reportados pela Bybit; não agregar a outros venues.",
            "Livro é snapshot público; não representa fila futura nem garante execução.",
        ] + errors,
    }


def fetch_spot_ohlc(symbol: str, interval: str, limit: int = 100) -> tuple[list[list[Any]], dict[str, Any]]:
    """Fetch only closed Bybit Spot candles with bounded backward pagination."""
    symbol = _validate_symbol(symbol)
    if interval not in INTERVALS:
        raise ValueError("Timeframe Bybit Spot não suportado.")
    if type(limit) is not int or not 60 <= limit <= MAX_HISTORY_CANDLES:
        raise ValueError("Limite Bybit Spot deve estar entre 60 e 3.000 candles.")
    interval_code, duration_seconds = INTERVALS[interval]
    interval_ms = duration_seconds * 1000
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    end_ms: int | None = now_ms
    collected: dict[int, list[Any]] = {}
    pages = 0
    while len(collected) < limit and pages < 3:
        page_limit = min(1000, limit - len(collected))
        result = _fetch_json("/v5/market/kline", {
            "category": "spot", "symbol": symbol, "interval": interval_code,
            "end": end_ms, "limit": page_limit,
        })
        rows = result.get("list")
        if not isinstance(rows, list):
            raise BybitDataError("Histórico Bybit sem lista de candles.")
        if not rows:
            break
        oldest: int | None = None
        for raw in rows:
            if not isinstance(raw, (list, tuple)) or len(raw) < 7:
                raise BybitDataError("Candle OHLC Bybit incompleto.")
            timestamp = int(_number(raw[0], "kline.startTime", nonnegative=True))
            oldest = timestamp if oldest is None else min(oldest, timestamp)
            close_time = timestamp + interval_ms - 1
            if close_time >= now_ms:
                continue
            open_price = _number(raw[1], "open", positive=True)
            high = _number(raw[2], "high", positive=True)
            low = _number(raw[3], "low", positive=True)
            close = _number(raw[4], "close", positive=True)
            volume_base = _number(raw[5], "volume", nonnegative=True)
            volume_quote = _number(raw[6], "turnover", nonnegative=True)
            if low > min(open_price, close) or high < max(open_price, close) or low > high:
                raise BybitDataError("Candle OHLC Bybit com faixa inconsistente.")
            collected[timestamp] = [
                timestamp, str(open_price), str(high), str(low), str(close),
                str(volume_base), close_time, str(volume_quote), None, None, None, None,
            ]
        pages += 1
        if oldest is None or end_ms is None or oldest >= end_ms:
            break
        end_ms = oldest - 1
        if len(rows) < page_limit:
            break
    candles = [collected[key] for key in sorted(collected)][-limit:]
    if len(candles) < 60:
        raise BybitDataError(f"Bybit retornou apenas {len(candles)} candles fechados; são necessários pelo menos 60.")
    meta = {
        "venue": "bybit", "market": "Bybit Spot", "symbol": symbol,
        "interval": interval, "source": "Bybit V5 public Spot kline endpoint",
        "volume_semantics": "source_reported_base_asset_trade_volume",
        "latest_closed_candle_volume_base": float(candles[-1][5]),
        "latest_closed_candle_volume_quote": float(candles[-1][7]),
        "closed_candles_returned": len(candles), "pages_fetched": pages,
        "taker_buy_volume": "unavailable_from_spot_kline",
        "limitations": [
            "Volume OHLC e turnover quote são valores reportados pela Bybit.",
            "O endpoint kline não fornece taker-buy volume; agressão compradora não é inferida.",
            "Spread histórico bid-ask não é fornecido; custos de backtest são premissas explícitas.",
            "Paginação limitada a 3.000 candles por chamada da Central.",
        ],
        "execution": "disabled",
    }
    return candles, meta
