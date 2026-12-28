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


def fetch_futures_context(symbol: str) -> dict[str, Any]:
    """Fetch mark/funding and open interest concurrently, returning partial data safely."""
    symbol = str(symbol or "").strip().upper()
    if not SYMBOL_PATTERN.fullmatch(symbol):
        raise ValueError("Símbolo inválido. Use letras e números, por exemplo BTCUSDT.")

    query = urlencode({"symbol": symbol})
    results: dict[str, Any] = {}
    errors: list[str] = []
    with ThreadPoolExecutor(max_workers=2) as executor:
        mark_future = executor.submit(_fetch_json, MARK_PRICE_URL + "?" + query)
        oi_future = executor.submit(_fetch_json, OPEN_INTEREST_URL + "?" + query)
        try:
            results["mark"] = mark_future.result(timeout=7)
        except Exception as exc:
            errors.append(str(exc)[:180])
        try:
            results["open_interest"] = oi_future.result(timeout=7)
        except Exception as exc:
            errors.append(str(exc)[:180])

    mark_data = results.get("mark")
    oi_data = results.get("open_interest")
    mark_price = index_price = funding_rate = None
    next_funding_at = mark_data_at = oi_data_at = None
    open_interest = notional = None
    funding_bias = None

    if mark_data is not None and not isinstance(mark_data, dict):
        errors.append("Resposta inválida do endpoint mark/funding.")
        mark_data = None
    if oi_data is not None and not isinstance(oi_data, dict):
        errors.append("Resposta inválida do endpoint open interest.")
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
            if funding_rate > 1e-8:
                funding_bias = "longs_pay_shorts"
            elif funding_rate < -1e-8:
                funding_bias = "shorts_pay_longs"
            else:
                funding_bias = "near_zero"
        except FuturesDataError as exc:
            errors.append(str(exc))
            mark_data = None
            mark_price = index_price = funding_rate = None
            next_funding_at = mark_data_at = funding_bias = None

    if isinstance(oi_data, dict):
        try:
            if oi_data.get("symbol") != symbol:
                raise FuturesDataError("Símbolo divergente na resposta open interest.")
            open_interest = _finite_number(
                oi_data.get("openInterest"), "openInterest", nonnegative=True
            )
            oi_data_at = _iso_ms(oi_data.get("time"), "time")
        except FuturesDataError as exc:
            errors.append(str(exc))
            oi_data = None
            open_interest = oi_data_at = None

    basis_pct = (
        (mark_price / index_price - 1.0) * 100.0
        if mark_price is not None and index_price is not None else None
    )
    if open_interest is not None and mark_price is not None:
        notional = open_interest * mark_price

    if mark_data is None and oi_data is None:
        raise FuturesDataError(
            "Não foi possível obter mark price/funding nem open interest na API pública de futuros."
        )
    status = "available" if mark_data is not None and oi_data is not None else "partial"
    limitations = [
        "Open interest é um retrato agregado, não revela posição líquida nem direção por si só.",
        "Funding rate é a última taxa informada pela Binance; não é anualizada nem previsão de preço.",
        "Notional de open interest é estimado por quantidade × mark price; não é exposição líquida da conta.",
        "Dados de futuros são separados da liquidez Spot e não substituem o livro de ofertas Spot.",
    ]
    if errors:
        limitations.append("Uma das fontes públicas de futuros falhou: " + " | ".join(errors))

    return {
        "status": status,
        "symbol": symbol,
        "market": "Binance USD-M Futures",
        "source": "Binance USD-M Futures public market-data API",
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "mark_price": mark_price,
        "index_price": index_price,
        "mark_index_basis_pct": round(basis_pct, 8) if basis_pct is not None else None,
        "last_funding_rate": funding_rate,
        "last_funding_rate_pct": (
            round(funding_rate * 100.0, 8) if funding_rate is not None else None
        ),
        "funding_bias": funding_bias,
        "next_funding_at": next_funding_at,
        "mark_data_at": mark_data_at,
        "open_interest_contracts": open_interest,
        "open_interest_notional_usdt_estimate": (
            round(notional, 8) if notional is not None else None
        ),
        "open_interest_data_at": oi_data_at,
        "limitations": limitations,
        "execution": "disabled",
    }
