"""Public OKX Spot market-data adapter.

Read-only public endpoints only. No API credentials, account access, order
placement, transfers, or private API calls are implemented.
"""
from __future__ import annotations

import json
import math
import re
import threading
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from typing import Any

BASE_URL = "https://www.okx.com/api/v5"
INST_ID_PATTERN = re.compile(r"^[A-Z0-9]{2,15}-[A-Z0-9]{2,15}$")
BAR_MAP = {
    "1m": ("1m", 60), "5m": ("5m", 300), "15m": ("15m", 900),
    "30m": ("30m", 1800), "1h": ("1H", 3600), "4h": ("4H", 14400),
    "1d": ("1Dutc", 86400), "1w": ("1Wutc", 604800),
}
MAX_HISTORY_CANDLES = 3000
_REQUEST_LOCK = threading.Lock()
_LAST_REQUEST_COMPLETED = 0.0
MIN_REQUEST_INTERVAL_SECONDS = 0.1


class OkxDataError(RuntimeError):
    """OKX public market data is unavailable or invalid."""


def _number(value: Any, label: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise OkxDataError(f"Campo OKX inválido: {label}.") from exc
    if not math.isfinite(number):
        raise OkxDataError(f"Campo OKX não finito: {label}.")
    if positive and number <= 0:
        raise OkxDataError(f"Campo OKX deve ser positivo: {label}.")
    if nonnegative and number < 0:
        raise OkxDataError(f"Campo OKX não pode ser negativo: {label}.")
    return number


def _fetch_json(path: str, params: dict[str, Any]) -> list[Any]:
    global _LAST_REQUEST_COMPLETED
    url = BASE_URL + "/" + path + "?" + urlencode(params)
    request = Request(url, headers={"User-Agent": "CentralDeInteligencias/0.4"})
    try:
        with _REQUEST_LOCK:
            wait = MIN_REQUEST_INTERVAL_SECONDS - (time.monotonic() - _LAST_REQUEST_COMPLETED)
            if wait > 0:
                time.sleep(wait)
            try:
                with urlopen(request, timeout=8) as response:
                    payload = json.loads(response.read().decode("utf-8"))
            finally:
                _LAST_REQUEST_COMPLETED = time.monotonic()
    except HTTPError as exc:
        raise OkxDataError(f"OKX respondeu HTTP {exc.code}.") from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise OkxDataError(f"Falha de rede ou resposta inválida na OKX ({type(exc).__name__}).") from exc
    if not isinstance(payload, dict):
        raise OkxDataError("Resposta pública OKX em formato inválido.")
    if str(payload.get("code", "")) != "0":
        message = str(payload.get("msg") or "erro sem descrição")[:200]
        raise OkxDataError("OKX rejeitou a consulta pública: " + message)
    data = payload.get("data")
    if not isinstance(data, list):
        raise OkxDataError("Resposta pública OKX sem lista de dados.")
    return data


def _validate_inst_id(inst_id: str) -> str:
    candidate = str(inst_id or "").strip().upper()
    if not INST_ID_PATTERN.fullmatch(candidate):
        raise ValueError("Instrumento inválido. Use o formato Spot OKX, por exemplo BTC-USDT.")
    return candidate


def _parse_ticker(rows: list[Any], inst_id: str) -> dict[str, Any]:
    if len(rows) != 1 or not isinstance(rows[0], dict):
        raise OkxDataError("Ticker OKX ausente ou ambíguo.")
    row = rows[0]
    if row.get("instId") != inst_id:
        raise OkxDataError("Ticker OKX retornou instrumento diferente do solicitado.")
    last = _number(row.get("last"), "last", positive=True)
    bid = _number(row.get("bidPx"), "bidPx", positive=True)
    ask = _number(row.get("askPx"), "askPx", positive=True)
    bid_size = _number(row.get("bidSz"), "bidSz", nonnegative=True)
    ask_size = _number(row.get("askSz"), "askSz", nonnegative=True)
    spread = (ask - bid) / ((ask + bid) / 2) * 10000 if ask >= bid else None
    return {
        "status": "available", "inst_id": inst_id, "last_price": last,
        "best_bid": bid, "best_ask": ask, "best_bid_size_base": bid_size,
        "best_ask_size_base": ask_size, "spread_bps": round(spread, 4) if spread is not None else None,
        "open_24h": _number(row.get("open24h"), "open24h", positive=True),
        "high_24h": _number(row.get("high24h"), "high24h", positive=True),
        "low_24h": _number(row.get("low24h"), "low24h", positive=True),
        "volume_24h_base": _number(row.get("vol24h"), "vol24h", nonnegative=True),
        "volume_24h_quote": _number(row.get("volCcy24h"), "volCcy24h", nonnegative=True),
        "observed_at": datetime.fromtimestamp(_number(row.get("ts"), "ts", positive=True) / 1000, timezone.utc).isoformat(), 
        "observed_at_source": "exchange_event_timestamp",
        "volume_semantics": "OKX Spot vol24h is base-asset quantity; volCcy24h is quote-currency quantity.",
    }


def _parse_book(rows: list[Any], inst_id: str) -> dict[str, Any]:
    if len(rows) != 1 or not isinstance(rows[0], dict):
        raise OkxDataError("Livro OKX ausente ou ambíguo.")
    row = rows[0]
    try:
        bids_raw, asks_raw = row["bids"], row["asks"]
    except (KeyError, TypeError) as exc:
        raise OkxDataError("Livro OKX sem bids/asks.") from exc
    if not isinstance(bids_raw, list) or not isinstance(asks_raw, list) or not bids_raw or not asks_raw:
        raise OkxDataError("Livro OKX vazio.")
    def levels(raw: list[Any], side: str) -> list[dict[str, float]]:
        parsed = []
        for item in raw[:20]:
            if not isinstance(item, (list, tuple)) or len(item) < 2:
                raise OkxDataError(f"Nível {side} do livro OKX inválido.")
            price = _number(item[0], f"{side}.price", positive=True)
            size = _number(item[1], f"{side}.size", nonnegative=True)
            parsed.append({"price": price, "size": size, "quote": price * size})
        return parsed
    bids, asks = levels(bids_raw, "bid"), levels(asks_raw, "ask")
    best_bid, best_ask = bids[0]["price"], asks[0]["price"]
    if best_ask < best_bid:
        raise OkxDataError("Livro OKX cruzado; snapshot não utilizável para análise.")
    mid = (best_bid + best_ask) / 2
    def depth(side: list[dict[str, float]], low: float, high: float) -> float:
        return sum(x["quote"] for x in side if low <= x["price"] <= high)
    bid_1 = depth(bids, mid * 0.99, mid)
    ask_1 = depth(asks, mid, mid * 1.01)
    total = bid_1 + ask_1
    ts = _number(row.get("ts"), "book.ts", positive=True)
    return {
        "status": "available", "inst_id": inst_id, "best_bid": best_bid,
        "best_ask": best_ask, "mid_price": mid,
        "spread_bps": round((best_ask - best_bid) / mid * 10000, 4),
        "bid_depth_quote_1pct": round(bid_1, 8),
        "ask_depth_quote_1pct": round(ask_1, 8),
        "depth_imbalance_1pct": round((bid_1 - ask_1) / total, 6) if total else None,
        "depth_imbalance": round((bid_1 - ask_1) / total, 6) if total else None,
        "source": "OKX Spot public order book",
        "levels_received": min(len(bids_raw), 20) + min(len(asks_raw), 20),
        "observed_at": datetime.fromtimestamp(ts / 1000, timezone.utc).isoformat(),
        "observed_at_source": "exchange_event_timestamp",
        "sequence_id": row.get("seqId"),
    }


def fetch_spot_context(inst_id: str) -> dict[str, Any]:
    """Fetch public Spot ticker and order-book snapshots for an OKX instrument."""
    inst_id = _validate_inst_id(inst_id)
    results: dict[str, Any] = {}
    errors: list[str] = []
    for name, path, params in (
        ("ticker", "market/ticker", {"instId": inst_id}),
        ("order_book", "market/books", {"instId": inst_id, "sz": "20"}),
    ):
        try:
            results[name] = _fetch_json(path, params)
        except OkxDataError as exc:
            errors.append(f"{name}: {str(exc)[:160]}")
    ticker = book = None
    if "ticker" in results:
        try:
            ticker = _parse_ticker(results["ticker"], inst_id)
        except OkxDataError as exc:
            errors.append("ticker: " + str(exc))
    if "order_book" in results:
        try:
            book = _parse_book(results["order_book"], inst_id)
        except OkxDataError as exc:
            errors.append("order_book: " + str(exc))
    if ticker is None and book is None:
        raise OkxDataError("Nenhum feed público OKX retornou dados válidos. " + " | ".join(errors))
    limitations = [
        "Ticker e livro são snapshots públicos da OKX Spot; não devem ser agregados a volumes de outras venues.",
        "Volume 24h é janela móvel e não substitui volume de candle.",
        "Livro é snapshot pontual; profundidade não garante execução nem mede impacto para qualquer tamanho.",
        "Dados OHLC públicos não fornecem taker-buy volume nesta integração; a Central não infere agressão compradora.",
    ]
    if errors:
        limitations.append("Uma ou mais fontes falharam: " + " | ".join(errors))
    return {
        "status": "available" if ticker is not None and book is not None else "partial",
        "venue": "okx", "market": "OKX Spot", "symbol": inst_id,
        "source": "OKX public Market Data API", "observed_at": datetime.now(timezone.utc).isoformat(),
        "ticker_24h": ticker, "order_book": book,
        "data_quality": {"ticker_24h": "available" if ticker is not None else "unavailable",
                         "order_book": "available" if book is not None else "unavailable"},
        "limitations": limitations, "execution": "disabled",
    }


def fetch_spot_ohlc(inst_id: str, interval: str, limit: int = 100) -> tuple[list[list[Any]], dict[str, Any]]:
    """Fetch completed OKX Spot candles with bounded backward pagination."""
    inst_id = _validate_inst_id(inst_id)
    if interval not in BAR_MAP:
        raise ValueError("Timeframe OKX Spot não suportado.")
    if type(limit) is not int or not 60 <= limit <= MAX_HISTORY_CANDLES:
        raise ValueError("Limite OKX Spot deve estar entre 60 e 3.000 candles.")
    bar, duration_seconds = BAR_MAP[interval]
    interval_ms = duration_seconds * 1000
    collected: dict[int, list[Any]] = {}
    after: str | None = None
    pages = 0
    while len(collected) < limit and pages < 12:
        page_limit = min(300, limit - len(collected))
        params: dict[str, Any] = {"instId": inst_id, "bar": bar, "limit": str(page_limit)}
        if after is not None:
            params["after"] = after
        rows = _fetch_json("market/history-candles", params)
        if not rows:
            break
        oldest: int | None = None
        for raw in rows:
            if not isinstance(raw, (list, tuple)) or len(raw) < 9:
                raise OkxDataError("Candle OHLC OKX incompleto.")
            timestamp = int(_number(raw[0], "candle.ts", nonnegative=True))
            oldest = timestamp if oldest is None else min(oldest, timestamp)
            if str(raw[8]) != "1":
                continue
            open_price = _number(raw[1], "open", positive=True)
            high = _number(raw[2], "high", positive=True)
            low = _number(raw[3], "low", positive=True)
            close = _number(raw[4], "close", positive=True)
            volume_base = _number(raw[5], "vol", nonnegative=True)
            volume_quote_ccy = _number(raw[6], "volCcy", nonnegative=True)
            volume_quote = _number(raw[7], "volCcyQuote", nonnegative=True)
            if low > min(open_price, close) or high < max(open_price, close) or low > high:
                raise OkxDataError("Candle OHLC OKX com faixa inconsistente.")
            collected[timestamp] = [
                timestamp, str(open_price), str(high), str(low), str(close),
                str(volume_base), timestamp + interval_ms - 1, str(volume_quote),
                None, None, None, None,
            ]
        pages += 1
        if oldest is None or after == str(oldest):
            break
        after = str(oldest)
        if len(rows) < page_limit:
            break
    candles = [collected[key] for key in sorted(collected)][-limit:]
    if len(candles) < 60:
        raise OkxDataError(f"OKX retornou apenas {len(candles)} candles fechados; são necessários pelo menos 60.")
    meta = {
        "venue": "okx", "market": "OKX Spot", "inst_id": inst_id,
        "interval": interval, "source": "OKX public history-candles endpoint",
        "volume_semantics": "source_reported_base_asset_trade_volume",
        "latest_closed_candle_volume_base": float(candles[-1][5]),
        "latest_closed_candle_volume_quote": float(candles[-1][7]),
        "closed_candles_returned": len(candles), "pages_fetched": pages,
        "taker_buy_volume": "unavailable_from_public_OHLC",
        "limitations": [
            "Volume OHLC é volume negociado em ativo-base informado pela OKX.",
            "Taker-buy volume não é fornecido por este endpoint e não é inferido.",
            "Spread histórico bid-ask não é fornecido; spread de backtest deve ser uma premissa explícita.",
            "Paginação limitada a 3.000 candles por chamada da Central.",
        ],
    }
    return candles, meta
