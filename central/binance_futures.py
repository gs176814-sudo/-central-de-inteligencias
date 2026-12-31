"""Public Binance USD-M Futures context for market-intelligence analysis.

Only public market-data endpoints are used. No account credentials, orders,
positions, margin changes, or trading permissions are accessed.
"""
from __future__ import annotations

import json
import math
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from typing import Any

from central.market_intelligence import SYMBOL_PATTERN

BASE_URL = "https://fapi.binance.com"
MARK_PRICE_URL = BASE_URL + "/fapi/v1/premiumIndex"
OPEN_INTEREST_URL = BASE_URL + "/fapi/v1/openInterest"


class FuturesDataError(RuntimeError):
    """Public USD-M Futures market data is unavailable or invalid."""


def _fetch_json(url: str) -> Any:
    request = Request(url, headers={"User-Agent": "CentralDeInteligencias/0.4"})
    try:
        with urlopen(request, timeout=6) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise FuturesDataError(
            f"Binance USD-M Futures Market Data respondeu HTTP {exc.code}."
        ) from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise FuturesDataError(
            f"Falha de rede ou resposta inválida no contexto de futuros ({type(exc).__name__})."
        ) from exc


def _finite_number(value: Any, label: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise FuturesDataError(f"Campo inválido na fonte de futuros: {label}.") from exc
    if not math.isfinite(number) or (positive and number <= 0) or (nonnegative and number < 0):
        raise FuturesDataError(f"Valor fora do intervalo válido na fonte de futuros: {label}.")
    return number


def _iso_ms(value: Any, label: str) -> str | None:
    if value is None:
        return None
    try:
        timestamp = int(value)
        if timestamp <= 0:
            raise ValueError("timestamp")
        return datetime.fromtimestamp(timestamp / 1000, timezone.utc).isoformat()
    except (TypeError, ValueError, OverflowError, OSError) as exc:
        raise FuturesDataError(f"Timestamp inválido na fonte de futuros: {label}.") from exc


def _parse_order_book(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise FuturesDataError("Resposta inválida do livro de ofertas Futures.")
    raw_bids, raw_asks = payload.get("bids"), payload.get("asks")
    if not isinstance(raw_bids, list) or not isinstance(raw_asks, list) or not raw_bids or not raw_asks:
        raise FuturesDataError("Livro Futures sem níveis bid/ask.")
    bids: list[tuple[float, float]] = []
    asks: list[tuple[float, float]] = []
    try:
        for row in raw_bids:
            if not isinstance(row, (list, tuple)) or len(row) < 2:
                raise ValueError("bid")
            bids.append((_finite_number(row[0], "bid price", positive=True), _finite_number(row[1], "bid quantity", nonnegative=True)))
        for row in raw_asks:
            if not isinstance(row, (list, tuple)) or len(row) < 2:
                raise ValueError("ask")
            asks.append((_finite_number(row[0], "ask price", positive=True), _finite_number(row[1], "ask quantity", nonnegative=True)))
    except (TypeError, ValueError) as exc:
        raise FuturesDataError("Nível inválido no livro Futures.") from exc
    if any(bids[j][0] < bids[j + 1][0] for j in range(len(bids) - 1)):
        raise FuturesDataError("Lado comprador do livro Futures fora de ordem.")
    if any(asks[j][0] > asks[j + 1][0] for j in range(len(asks) - 1)):
        raise FuturesDataError("Lado vendedor do livro Futures fora de ordem.")
    best_bid, best_bid_qty = bids[0]
    best_ask, best_ask_qty = asks[0]
    if best_ask <= best_bid:
        raise FuturesDataError("Livro Futures cruzado ou spread não positivo.")
    mid = (best_bid + best_ask) / 2.0
    bid_depth = sum(price * qty for price, qty in bids if price >= mid * 0.99)
    ask_depth = sum(price * qty for price, qty in asks if price <= mid * 1.01)
    total_depth = bid_depth + ask_depth
    return {
        "status": "available", "best_bid": best_bid, "best_bid_quantity": best_bid_qty,
        "best_ask": best_ask, "best_ask_quantity": best_ask_qty, "mid_price": mid,
        "spread_bps": (best_ask - best_bid) / mid * 10000.0,
        "bid_depth_quote_1pct": bid_depth, "ask_depth_quote_1pct": ask_depth,
        "depth_imbalance": (bid_depth - ask_depth) / total_depth if total_depth > 0 else None,
        "levels_received": min(len(bids), len(asks)),
        "exchange_time": _iso_ms(payload.get("T", payload.get("E")), "orderBookTime"),
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "limitations": [
            "Livro Futures é snapshot pontual; não representa fila completa nem garante execução.",
            "RPI pode não estar incluído no livro padrão e a profundidade muda continuamente.",
            "Profundidade em USDT considera níveis dentro de 1% do mid e não mede impacto para qualquer tamanho de ordem.",
        ],
    }


def _parse_ticker_24h(payload: Any, symbol: str) -> dict[str, Any]:
    if not isinstance(payload, dict) or payload.get("symbol") != symbol:
        raise FuturesDataError("Resposta ticker 24h Futures inválida ou com símbolo divergente.")
    change = _finite_number(payload.get("priceChangePercent"), "priceChangePercent")
    quote_volume = _finite_number(payload.get("quoteVolume"), "quoteVolume", nonnegative=True)
    last_price = _finite_number(payload.get("lastPrice"), "lastPrice", positive=True)
    high_price = _finite_number(payload.get("highPrice"), "highPrice", positive=True)
    low_price = _finite_number(payload.get("lowPrice"), "lowPrice", positive=True)
    if low_price > high_price:
        raise FuturesDataError("Faixa high/low inválida no ticker Futures.")
    try:
        trade_count = int(payload.get("count"))
        if trade_count < 0:
            raise ValueError("count")
    except (TypeError, ValueError, OverflowError) as exc:
        raise FuturesDataError("Contagem de negócios inválida no ticker Futures.") from exc
    return {
        "status": "available", "price_change_pct": change, "quote_volume_usdt": quote_volume,
        "last_price": last_price, "high_price": high_price, "low_price": low_price,
        "trade_count": trade_count, "close_time": _iso_ms(payload.get("closeTime"), "tickerCloseTime"),
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "limitations": ["Estatísticas de janela móvel de 24 horas; não equivalem ao volume de um candle específico."],
    }


def fetch_futures_context(symbol: str) -> dict[str, Any]:
    """Fetch public USD-M mark/funding, open interest, order-book depth and 24h ticker."""
    symbol = str(symbol or "").strip().upper()
    if not SYMBOL_PATTERN.fullmatch(symbol):
        raise ValueError("Símbolo inválido. Use letras e números, por exemplo BTCUSDT.")
    query = urlencode({"symbol": symbol})
    endpoints = {
        "mark": MARK_PRICE_URL + "?" + query,
        "open_interest": OPEN_INTEREST_URL + "?" + query,
        "order_book": BASE_URL + "/fapi/v1/depth?" + urlencode({"symbol": symbol, "limit": 20}),
        "ticker_24h": BASE_URL + "/fapi/v1/ticker/24hr?" + query,
    }
    results: dict[str, Any] = {}
    errors: list[str] = []
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {name: executor.submit(_fetch_json, url) for name, url in endpoints.items()}
        for name, future in futures.items():
            try:
                results[name] = future.result(timeout=8)
            except Exception as exc:
                errors.append(f"{name}: {str(exc)[:160]}")
    mark_data, oi_data = results.get("mark"), results.get("open_interest")
    mark_price = index_price = funding_rate = None
    next_funding_at = mark_data_at = oi_data_at = None
    open_interest = notional = None
    funding_bias = None
    if mark_data is not None and not isinstance(mark_data, dict):
        errors.append("mark: resposta em formato inválido.")
        mark_data = None
    if oi_data is not None and not isinstance(oi_data, dict):
        errors.append("open_interest: resposta em formato inválido.")
        oi_data = None
    if isinstance(mark_data, dict):
        try:
            if mark_data.get("symbol") != symbol:
                raise FuturesDataError("Símbolo divergente na resposta mark/funding.")
            mark_price = _finite_number(mark_data.get("markPrice"), "markPrice", positive=True)
            index_price = _finite_number(mark_data.get("indexPrice"), "indexPrice", positive=True)
            funding_rate = _finite_number(mark_data.get("lastFundingRate"), "lastFundingRate")
            next_funding_at = _iso_ms(mark_data.get("nextFundingTime"), "nextFundingTime")
            mark_data_at = _iso_ms(mark_data.get("time"), "time")
            funding_bias = "longs_pay_shorts" if funding_rate > 1e-8 else "shorts_pay_longs" if funding_rate < -1e-8 else "near_zero"
        except FuturesDataError as exc:
            errors.append("mark: " + str(exc))
            mark_data = None
            mark_price = index_price = funding_rate = None
            next_funding_at = mark_data_at = funding_bias = None
    if isinstance(oi_data, dict):
        try:
            if oi_data.get("symbol") != symbol:
                raise FuturesDataError("Símbolo divergente na resposta open interest.")
            open_interest = _finite_number(oi_data.get("openInterest"), "openInterest", nonnegative=True)
            oi_data_at = _iso_ms(oi_data.get("time"), "time")
        except FuturesDataError as exc:
            errors.append("open_interest: " + str(exc))
            oi_data = None
            open_interest = oi_data_at = None
    order_book = None
    if "order_book" in results:
        try:
            order_book = _parse_order_book(results["order_book"])
        except FuturesDataError as exc:
            errors.append("order_book: " + str(exc))
    ticker_24h = None
    if "ticker_24h" in results:
        try:
            ticker_24h = _parse_ticker_24h(results["ticker_24h"], symbol)
        except FuturesDataError as exc:
            errors.append("ticker_24h: " + str(exc))
    basis_pct = (mark_price / index_price - 1.0) * 100.0 if mark_price is not None and index_price is not None else None
    if open_interest is not None and mark_price is not None:
        notional = open_interest * mark_price
    if mark_data is None and oi_data is None:
        raise FuturesDataError("Não foi possível obter mark price/funding nem open interest na API pública de futuros.")
    status = "available" if mark_data is not None and oi_data is not None else "partial"
    limitations = [
        "Open interest é um retrato agregado, não revela posição líquida nem direção por si só.",
        "Funding rate é a última taxa informada pela Binance; não é anualizada nem previsão de preço.",
        "Notional de open interest é estimado por quantidade × mark price; não é exposição líquida da conta.",
        "Dados de futuros são separados da liquidez Spot e não substituem o livro de ofertas Spot.",
        "Livro de ofertas e ticker 24h são snapshots/estatísticas públicos; não representam execução garantida.",
    ]
    if errors:
        limitations.append("Uma ou mais fontes públicas de futuros falharam ou foram rejeitadas: " + " | ".join(errors))
    return {
        "status": status, "symbol": symbol, "market": "Binance USD-M Futures",
        "source": "Binance USD-M Futures public market-data API",
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "mark_price": mark_price, "index_price": index_price,
        "mark_index_basis_pct": round(basis_pct, 8) if basis_pct is not None else None,
        "last_funding_rate": funding_rate,
        "last_funding_rate_pct": round(funding_rate * 100.0, 8) if funding_rate is not None else None,
        "funding_bias": funding_bias, "next_funding_at": next_funding_at,
        "mark_data_at": mark_data_at, "open_interest_contracts": open_interest,
        "open_interest_notional_usdt_estimate": round(notional, 8) if notional is not None else None,
        "open_interest_data_at": oi_data_at, "order_book": order_book, "ticker_24h": ticker_24h,
        "data_quality": {
            "mark_funding": "available" if mark_data is not None else "unavailable",
            "open_interest": "available" if oi_data is not None else "unavailable",
            "order_book": "available" if order_book is not None else "unavailable",
            "ticker_24h": "available" if ticker_24h is not None else "unavailable",
        },
        "limitations": limitations, "execution": "disabled",
    }
