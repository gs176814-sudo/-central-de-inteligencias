"""Public Kraken Spot market-data adapter.

Read-only only: public Ticker and Depth endpoints; no credentials, private
account endpoints, order placement, or transfer capabilities.
"""
from __future__ import annotations

import json
import math
import re
import time
import threading
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from typing import Any

BASE_URL = "https://api.kraken.com/0/public"
PAIR_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")
MIN_PUBLIC_REQUEST_INTERVAL_SECONDS = 1.0
_REQUEST_LOCK = threading.Lock()
_LAST_REQUEST_COMPLETED = 0.0


class KrakenDataError(RuntimeError):
    """Kraken public market data is unavailable or invalid."""


def _fetch_json(endpoint: str, params: dict[str, Any]) -> Any:
    url = BASE_URL + "/" + endpoint + "?" + urlencode(params)
    request = Request(url, headers={"User-Agent": "CentralDeInteligencias/0.4"})
    global _LAST_REQUEST_COMPLETED
    try:
        # Serialize requests process-wide and leave at least one second after
        # the previous public response, including concurrent user requests.
        with _REQUEST_LOCK:
            wait = MIN_PUBLIC_REQUEST_INTERVAL_SECONDS - (time.monotonic() - _LAST_REQUEST_COMPLETED)
            if wait > 0:
                time.sleep(wait)
            try:
                with urlopen(request, timeout=8) as response:
                    payload = json.loads(response.read().decode("utf-8"))
            finally:
                _LAST_REQUEST_COMPLETED = time.monotonic()
    except HTTPError as exc:
        raise KrakenDataError(f"Kraken Spot respondeu HTTP {exc.code}.") from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise KrakenDataError(f"Falha de rede ou resposta inválida na Kraken ({type(exc).__name__}).") from exc
    if not isinstance(payload, dict):
        raise KrakenDataError("Resposta pública da Kraken em formato inválido.")
    errors = payload.get("error")
    if errors:
        raise KrakenDataError("Kraken rejeitou a consulta pública: " + "; ".join(str(x) for x in errors)[:240])
    result = payload.get("result")
    if not isinstance(result, dict) or not result:
        raise KrakenDataError("Kraken retornou resultado público vazio.")
    return result


def _number(value: Any, label: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise KrakenDataError(f"Campo numérico inválido na Kraken: {label}.") from exc
    if not math.isfinite(number) or (positive and number <= 0) or (nonnegative and number < 0):
        raise KrakenDataError(f"Valor fora do intervalo válido na Kraken: {label}.")
    return number


def _result_item(result: dict[str, Any], label: str) -> tuple[str, dict[str, Any]]:
    items = [(key, value) for key, value in result.items() if key != "last"]
    if len(items) != 1 or not isinstance(items[0][1], dict):
        raise KrakenDataError(f"Resposta Kraken {label} ambígua ou sem par.")
    return items[0]


def _parse_ticker(result: dict[str, Any], requested_pair: str) -> dict[str, Any]:
    pair_key, item = _result_item(result, "Ticker")
    close = item.get("c")
    bid = item.get("b")
    ask = item.get("a")
    volume = item.get("v")
    if not all(isinstance(value, (list, tuple)) and value for value in (close, bid, ask, volume)):
        raise KrakenDataError("Ticker Kraken sem close, bid, ask ou volume.")
    last_price = _number(close[0], "last", positive=True)
    best_bid = _number(bid[0], "bid", positive=True)
    best_ask = _number(ask[0], "ask", positive=True)
    volume_24h = _number(volume[1] if len(volume) > 1 else volume[0], "volume24h", nonnegative=True)
    trades_24h = None
    if isinstance(item.get("t"), (list, tuple)) and len(item["t"]) > 1:
        try:
            trades_24h = int(item["t"][1])
            if trades_24h < 0:
                raise ValueError("negative")
        except (TypeError, ValueError, OverflowError) as exc:
            raise KrakenDataError("Contagem de negócios 24h inválida na Kraken.") from exc
    high_24h = _number(item["h"][1], "high24h", positive=True) if isinstance(item.get("h"), (list, tuple)) and len(item["h"]) > 1 else None
    low_24h = _number(item["l"][1], "low24h", positive=True) if isinstance(item.get("l"), (list, tuple)) and len(item["l"]) > 1 else None
    if high_24h is not None and low_24h is not None and low_24h > high_24h:
        raise KrakenDataError("Faixa high/low inválida no ticker Kraken.")
    if best_ask < best_bid:
        raise KrakenDataError("Ticker Kraken cruzado: ask abaixo do bid.")
    mid = (best_bid + best_ask) / 2.0
    return {
        "status": "available",
        "pair": pair_key,
        "requested_pair": requested_pair,
        "last_price": last_price,
        "best_bid": best_bid,
        "best_ask": best_ask,
        "spread_bps": (best_ask - best_bid) / mid * 10000.0,
        "volume_24h_base": volume_24h,
        "volume_window": "rolling_24h",
        "trades_24h": trades_24h,
        "vwap_24h": _number(item["p"][1], "vwap24h", positive=True) if isinstance(item.get("p"), (list, tuple)) and len(item["p"]) > 1 else None,
        "high_24h": high_24h,
        "low_24h": low_24h,
    }


def _parse_book(result: dict[str, Any], requested_pair: str) -> dict[str, Any]:
    pair_key, item = _result_item(result, "Depth")
    bids_raw, asks_raw = item.get("bids"), item.get("asks")
    if not isinstance(bids_raw, list) or not bids_raw or not isinstance(asks_raw, list) or not asks_raw:
        raise KrakenDataError("Livro Kraken sem níveis bid/ask.")
    bids: list[tuple[float, float]] = []
    asks: list[tuple[float, float]] = []
    for raw, target, label in ((bids_raw, bids, "bid"), (asks_raw, asks, "ask")):
        for row in raw:
            if not isinstance(row, (list, tuple)) or len(row) < 2:
                raise KrakenDataError(f"Nível {label} inválido no livro Kraken.")
            target.append((_number(row[0], label + "_price", positive=True),
                           _number(row[1], label + "_volume", nonnegative=True)))
    if any(bids[i][0] < bids[i + 1][0] for i in range(len(bids) - 1)):
        raise KrakenDataError("Lado comprador do livro Kraken fora de ordem.")
    if any(asks[i][0] > asks[i + 1][0] for i in range(len(asks) - 1)):
        raise KrakenDataError("Lado vendedor do livro Kraken fora de ordem.")
    best_bid, best_ask = bids[0][0], asks[0][0]
    if best_ask <= best_bid:
        raise KrakenDataError("Livro Kraken cruzado ou spread não positivo.")
    mid = (best_bid + best_ask) / 2.0
    bid_depth = sum(price * qty for price, qty in bids if price >= mid * 0.99)
    ask_depth = sum(price * qty for price, qty in asks if price <= mid * 1.01)
    total = bid_depth + ask_depth
    return {
        "status": "available", "pair": pair_key, "requested_pair": requested_pair,
        "best_bid": best_bid, "best_ask": best_ask, "mid_price": mid,
        "spread_bps": (best_ask - best_bid) / mid * 10000.0,
        "bid_depth_quote_1pct": bid_depth, "ask_depth_quote_1pct": ask_depth,
        "depth_imbalance": (bid_depth - ask_depth) / total if total > 0 else None,
        "levels_received": min(len(bids), len(asks)),
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "observed_at_source": "local_receipt_time",
        "source": "Kraken Spot public order book",
    }



KRAKEN_OHLC_INTERVALS = {
    "1m": 1, "5m": 5, "15m": 15, "30m": 30,
    "1h": 60, "4h": 240, "1d": 1440, "1w": 10080,
}


def fetch_spot_ohlc(pair: str, interval: str, limit: int = 100) -> tuple[list[list[Any]], dict[str, Any]]:
    """Fetch only completed Kraken Spot OHLC candles in the analyzer's common format."""
    pair = str(pair or "").strip().upper()
    interval = str(interval or "").strip()
    if not PAIR_PATTERN.fullmatch(pair):
        raise ValueError("Par inválido. Use a notação pública Kraken, por exemplo XBTUSD.")
    if interval not in KRAKEN_OHLC_INTERVALS:
        raise ValueError("Timeframe não suportado pela API pública Kraken Spot.")
    if type(limit) is not int or not 60 <= limit <= 500:
        raise ValueError("Limite Kraken Spot deve estar entre 60 e 500 candles.")
    interval_minutes = KRAKEN_OHLC_INTERVALS[interval]
    interval_ms = interval_minutes * 60_000
    result = _fetch_json("OHLC", {"pair": pair, "interval": interval_minutes})
    try:
        last_completed = _number(result.get("last"), "last_completed_timestamp", nonnegative=True)
    except KrakenDataError:
        raise
    items = [(key, value) for key, value in result.items() if key != "last"]
    if len(items) != 1 or not isinstance(items[0][1], list):
        raise KrakenDataError("Resposta Kraken OHLC ambígua ou sem par.")
    pair_key, rows = items[0]
    candles: list[list[Any]] = []
    latest_trade_count = None
    latest_vwap = None
    for raw in rows:
        if not isinstance(raw, (list, tuple)) or len(raw) < 8:
            raise KrakenDataError("Candle OHLC Kraken incompleto.")
        timestamp = _number(raw[0], "candle_timestamp", nonnegative=True)
        if timestamp > last_completed:
            continue
        open_price = _number(raw[1], "open", positive=True)
        high_price = _number(raw[2], "high", positive=True)
        low_price = _number(raw[3], "low", positive=True)
        close_price = _number(raw[4], "close", positive=True)
        vwap = _number(raw[5], "vwap", nonnegative=True)
        volume = _number(raw[6], "volume", nonnegative=True)
        try:
            trade_count = int(raw[7])
            if trade_count < 0:
                raise ValueError("negative")
        except (TypeError, ValueError, OverflowError) as exc:
            raise KrakenDataError("Contagem de negócios do candle Kraken inválida.") from exc
        if low_price > min(open_price, close_price) or high_price < max(open_price, close_price) or low_price > high_price:
            raise KrakenDataError("Candle OHLC Kraken com faixa inconsistente.")
        open_time_ms = int(round(timestamp * 1000))
        close_time_ms = open_time_ms + interval_ms - 1
        candles.append([open_time_ms, str(open_price), str(high_price), str(low_price),
                        str(close_price), str(volume), close_time_ms])
        latest_trade_count = trade_count
        latest_vwap = vwap
    if len(candles) < 60:
        raise KrakenDataError(f"Kraken retornou apenas {len(candles)} candles fechados; são necessários pelo menos 60.")
    candles = candles[-limit:]
    meta = {
        "venue": "kraken",
        "market": "Kraken Spot",
        "pair": pair_key,
        "requested_pair": pair,
        "interval": interval,
        "interval_minutes": interval_minutes,
        "source": "Kraken Spot public OHLC endpoint",
        "volume_semantics": "source_reported_base_asset_trade_volume",
        "taker_buy_volume": "unavailable_from_public_OHLC",
        "latest_closed_candle_trade_count": latest_trade_count,
        "latest_closed_candle_vwap": latest_vwap,
        "latest_closed_candle_volume": float(candles[-1][5]),
        "closed_candles_returned": len(candles),
        "last_completed_timestamp": last_completed,
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "execution": "disabled",
        "limitations": [
            "A API OHLC pública da Kraken fornece volume base e contagem de negócios, mas não taker-buy volume; agressão compradora não será inferida.",
            "A última vela ainda em formação é excluída usando o marcador last da resposta.",
            "Volume Kraken não deve ser agregado a volume Binance ou de outros venues.",
            "OHLC é dado de mercado público read-only; não fornece conta, saldo, margem ou execução.",
        ],
    }
    return candles, meta


def fetch_spot_context(pair: str) -> dict[str, Any]:
    """Fetch Kraken public Spot ticker and order book for one pair.

    Pair should use Kraken's public pair notation, e.g. XBTUSD or ETHUSD.
    """
    pair = str(pair or "").strip().upper()
    if not PAIR_PATTERN.fullmatch(pair):
        raise ValueError("Par inválido. Use a notação pública Kraken, por exemplo XBTUSD.")
    endpoints = {
        "ticker": ("Ticker", {"pair": pair}),
        "order_book": ("Depth", {"pair": pair, "count": 20}),
    }
    results: dict[str, Any] = {}
    errors: list[str] = []
    # _fetch_json applies a process-wide lock and minimum cadence.
    for name, (endpoint, params) in endpoints.items():
        try:
            results[name] = _fetch_json(endpoint, params)
        except Exception as exc:
            errors.append(f"{name}: {str(exc)[:160]}")
    ticker = book = None
    if "ticker" in results:
        try:
            ticker = _parse_ticker(results["ticker"], pair)
        except KrakenDataError as exc:
            errors.append("ticker: " + str(exc))
    if "order_book" in results:
        try:
            book = _parse_book(results["order_book"], pair)
        except KrakenDataError as exc:
            errors.append("order_book: " + str(exc))
    if ticker is None and book is None:
        raise KrakenDataError("Nenhuma fonte pública Kraken Spot retornou dados válidos. " + " | ".join(errors))
    limitations = [
        "Ticker e livro são dados públicos da Kraken Spot e não devem ser agregados a volumes de outras corretoras.",
        "Volume 24h é janela móvel e não substitui volume de candle.",
        "Livro é snapshot pontual; profundidade não garante execução nem mede impacto para qualquer tamanho.",
        "Par deve usar a notação pública Kraken; XBT representa BTC na nomenclatura da corretora.",
    ]
    if errors:
        limitations.append("Uma ou mais fontes falharam ou foram rejeitadas: " + " | ".join(errors))
    return {
        "status": "available" if ticker is not None and book is not None else "partial",
        "venue": "kraken",
        "market": "Kraken Spot",
        "symbol": pair,
        "source": "Kraken Spot public API",
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "ticker_24h": ticker,
        "order_book": book,
        "data_quality": {
            "ticker_24h": "available" if ticker is not None else "unavailable",
            "order_book": "available" if book is not None else "unavailable",
        },
        "limitations": limitations,
        "execution": "disabled",
    }
