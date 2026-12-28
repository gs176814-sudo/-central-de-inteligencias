"""Read-only Binance Cross Margin eligibility and price-index context.

Uses an API key header for MARKET_DATA endpoints only. No signed USER_DATA
calls, account balances, borrowing, repayment, transfers, or orders are used.
"""
from __future__ import annotations

import json
import math
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from typing import Any

from central.market_intelligence import SYMBOL_PATTERN

BASE_URL = "https://api.binance.com"
ALL_PAIRS_URL = BASE_URL + "/sapi/v1/margin/allPairs"
PRICE_INDEX_URL = BASE_URL + "/sapi/v1/margin/priceIndex"


class MarginDataError(RuntimeError):
    """Binance Margin read-only market data is unavailable or invalid."""


def _fetch_json(url: str, api_key: str) -> Any:
    request = Request(url, headers={
        "User-Agent": "CentralDeInteligencias/0.4",
        "X-MBX-APIKEY": api_key,
    })
    try:
        with urlopen(request, timeout=6) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise MarginDataError(
            f"Binance Margin Market Data respondeu HTTP {exc.code}."
        ) from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise MarginDataError(
            f"Falha de rede ou resposta inválida no contexto Margin ({type(exc).__name__})."
        ) from exc


def _positive(value: Any, label: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise MarginDataError(f"Campo inválido na fonte Margin: {label}.") from exc
    if not math.isfinite(number) or number <= 0:
        raise MarginDataError(f"Valor inválido na fonte Margin: {label}.")
    return number


def fetch_margin_context(symbol: str, api_key: str | None = None) -> dict[str, Any]:
    """Fetch cross-margin pair eligibility and margin price index, never account data."""
    symbol = str(symbol or "").strip().upper()
    if not SYMBOL_PATTERN.fullmatch(symbol):
        raise ValueError("Símbolo inválido. Use letras e números, por exemplo BTCUSDT.")
    key = (api_key or os.getenv("BINANCE_API_KEY", "")).strip()
    if not key:
        raise MarginDataError("BINANCE_API_KEY não está configurada no serviço.")

    query = urlencode({"symbol": symbol})
    errors: list[str] = []
    payloads: dict[str, Any] = {}
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = {
            "pairs": executor.submit(_fetch_json, ALL_PAIRS_URL + "?" + query, key),
            "price_index": executor.submit(_fetch_json, PRICE_INDEX_URL + "?" + query, key),
        }
        for name, future in futures.items():
            try:
                payloads[name] = future.result(timeout=7)
            except Exception as exc:
                errors.append(f"{name}: {str(exc)[:160]}")

    pair_payload = payloads.get("pairs")
    pair = None
    pairs_data_available = False
    if isinstance(pair_payload, list):
        pairs_data_available = True
        pair = next(
            (item for item in pair_payload
             if isinstance(item, dict) and item.get("symbol") == symbol),
            None,
        )
    elif isinstance(pair_payload, dict) and pair_payload.get("symbol") == symbol:
        pairs_data_available = True
        pair = pair_payload
    elif pair_payload is not None:
        errors.append("Resposta de pares Margin em formato inválido.")

    index_payload = payloads.get("price_index")
    price_index = None
    calc_time = None
    if isinstance(index_payload, dict):
        try:
            if index_payload.get("symbol") != symbol:
                raise MarginDataError("Símbolo divergente no price index Margin.")
            price_index = _positive(index_payload.get("price"), "priceIndex")
            raw_time = index_payload.get("calcTime")
            if raw_time is not None:
                time_ms = int(raw_time)
                if time_ms <= 0:
                    raise ValueError("calcTime")
                calc_time = datetime.fromtimestamp(time_ms / 1000, timezone.utc).isoformat()
        except (MarginDataError, TypeError, ValueError, OverflowError, OSError) as exc:
            errors.append("price_index: " + str(exc)[:160])
            price_index = calc_time = None
    elif index_payload is not None:
        errors.append("Resposta de price index Margin em formato inválido.")

    if pair is None and price_index is None:
        raise MarginDataError(
            "Não foi possível obter elegibilidade de par nem price index na API Margin."
            + ((" " + " | ".join(errors)) if errors else "")
        )

    status = "available" if pairs_data_available and price_index is not None else "partial"
    limitations = [
        "A consulta cobre elegibilidade de Cross Margin e price index; não confirma disponibilidade de crédito na conta.",
        "Não consulta dívida, nível de margem, preço de liquidação, saldo, capacidade de empréstimo ou juros personalizados.",
        "Taxa de empréstimo por hora exige endpoint USER_DATA assinado e não é consultada neste módulo.",
        "Nenhum empréstimo, transferência, repay ou ordem é enviado.",
    ]
    if errors:
        limitations.append("Uma ou mais fontes públicas autenticadas falharam: " + " | ".join(errors))

    return {
        "status": status,
        "symbol": symbol,
        "market": "Binance Cross Margin",
        "source": "Binance Margin MARKET_DATA REST API",
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "cross_margin_pair_available": (
            bool(pair.get("isMarginTrade")) if pair else False if pairs_data_available else None
        ),
        "buy_allowed_by_pair": (
            bool(pair.get("isBuyAllowed")) if pair else False if pairs_data_available else None
        ),
        "sell_allowed_by_pair": (
            bool(pair.get("isSellAllowed")) if pair else False if pairs_data_available else None
        ),
        "base_asset": pair.get("base") if pair else None,
        "quote_asset": pair.get("quote") if pair else None,
        "margin_price_index": price_index,
        "price_index_calculated_at": calc_time,
        "limitations": limitations,
        "execution": "disabled",
    }
