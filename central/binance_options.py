"""Public Binance Options context for underlying-level market analysis.

Uses only public market-data endpoints. It does not access option accounts,
positions, margin, orders, or execution.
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

BASE_URL = "https://eapi.binance.com"
EXCHANGE_INFO_URL = BASE_URL + "/eapi/v1/exchangeInfo"
INDEX_URL = BASE_URL + "/eapi/v1/index"
MARK_URL = BASE_URL + "/eapi/v1/mark"


class OptionsDataError(RuntimeError):
    """Public Binance Options data is unavailable or invalid."""


def _fetch_json(url: str) -> Any:
    request = Request(url, headers={"User-Agent": "CentralDeInteligencias/0.4"})
    try:
        with urlopen(request, timeout=8) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise OptionsDataError(
            f"Binance Options Market Data respondeu HTTP {exc.code}."
        ) from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise OptionsDataError(
            f"Falha de rede ou resposta inválida em opções ({type(exc).__name__})."
        ) from exc


def _number(value: Any, label: str, *, positive: bool = False) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise OptionsDataError(f"Campo inválido na fonte de opções: {label}.") from exc
    if not math.isfinite(number) or (positive and number <= 0):
        raise OptionsDataError(f"Valor fora do intervalo válido na fonte de opções: {label}.")
    return number


def _optional_number(value: Any, *, positive: bool = False, nonnegative: bool = False) -> float | None:
    if value is None:
        return None
    try:
        number = float(value)
        return number if math.isfinite(number) and (not positive or number > 0) and (not nonnegative or number >= 0) else None
    except (TypeError, ValueError):
        return None


def fetch_options_context(underlying: str, max_contracts: int = 18) -> dict[str, Any]:
    """Return nearest-expiry, near-the-money contracts with mark prices and Greeks."""
    underlying = str(underlying or "").strip().upper()
    if not SYMBOL_PATTERN.fullmatch(underlying):
        raise ValueError("Ativo subjacente inválido. Use letras e números, por exemplo BTCUSDT.")
    if not 1 <= int(max_contracts) <= 30:
        raise ValueError("O limite de contratos deve ficar entre 1 e 30.")

    index_url = INDEX_URL + "?" + urlencode({"underlying": underlying})
    errors: list[str] = []
    payloads: dict[str, Any] = {}
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {
            "exchange": executor.submit(_fetch_json, EXCHANGE_INFO_URL),
            "index": executor.submit(_fetch_json, index_url),
            "marks": executor.submit(_fetch_json, MARK_URL),
        }
        for name, future in futures.items():
            try:
                payloads[name] = future.result(timeout=9)
            except Exception as exc:
                errors.append(f"{name}: {str(exc)[:160]}")

    exchange = payloads.get("exchange")
    if not isinstance(exchange, dict):
        raise OptionsDataError("Não foi possível obter o catálogo público de contratos de opções.")
    symbols = exchange.get("optionSymbols")
    if not isinstance(symbols, list):
        raise OptionsDataError("Catálogo de opções retornou formato incompatível.")

    now = datetime.now(timezone.utc)
    now_ms = int(now.timestamp() * 1000)
    active = []
    for item in symbols:
        if not isinstance(item, dict) or item.get("status") != "TRADING" or not item.get("symbol"):
            continue
        if item.get("underlying") != underlying:
            continue
        try:
            expiry_ms = int(item.get("expiryDate"))
            strike = _number(item.get("strikePrice"), "strikePrice", positive=True)
            expiry_at = datetime.fromtimestamp(expiry_ms / 1000, timezone.utc).isoformat()
        except (TypeError, ValueError, OptionsDataError, OverflowError, OSError):
            continue
        if expiry_ms <= now_ms or item.get("side") not in {"CALL", "PUT"}:
            continue
        active.append({
            "symbol": str(item.get("symbol", "")),
            "side": item["side"],
            "strike_price": strike,
            "expiry_ms": expiry_ms,
            "expiry_at": expiry_at,
            "underlying": underlying,
            "unit": item.get("unit"),
            "contract_type": item.get("contractType"),
        })
    if not active:
        raise OptionsDataError(f"Nenhum contrato de opções ativo encontrado para {underlying}.")

    index_data = payloads.get("index")
    index_price = None
    index_time = None
    if isinstance(index_data, dict):
        try:
            index_price = _number(index_data.get("indexPrice"), "indexPrice", positive=True)
            if index_data.get("time") is not None:
                index_time = datetime.fromtimestamp(
                    int(index_data["time"]) / 1000, timezone.utc
                ).isoformat()
        except (OptionsDataError, TypeError, ValueError, OverflowError, OSError) as exc:
            errors.append("index: " + str(exc)[:160])
            index_price = None

    expiry_dates = sorted({item["expiry_ms"] for item in active})[:3]
    selection_basis = "underlying_index_price" if index_price is not None else "median_strike_proxy_without_index"
    selected = []
    for expiry in expiry_dates:
        contracts = [item for item in active if item["expiry_ms"] == expiry]
        for side in ("CALL", "PUT"):
            same_side = [item for item in contracts if item["side"] == side]
            if not same_side:
                continue
            if index_price is not None:
                same_side.sort(key=lambda item: abs(item["strike_price"] - index_price))
            else:
                median_strike = sorted(item["strike_price"] for item in same_side)[len(same_side) // 2]
                same_side.sort(key=lambda item: abs(item["strike_price"] - median_strike))
            selected.extend(same_side[:max(1, max_contracts // 6)])
    selected = selected[:max_contracts]

    marks_payload = payloads.get("marks")
    if isinstance(marks_payload, dict):
        marks = [marks_payload]
    elif isinstance(marks_payload, list):
        marks = marks_payload
    else:
        marks = []
        errors.append("marks: resposta de mark price em formato inválido.")
    mark_map = {
        item.get("symbol"): item
        for item in marks if isinstance(item, dict) and item.get("symbol")
    }

    output = []
    for contract in selected:
        mark = mark_map.get(contract["symbol"], {})
        mark_price = _optional_number(mark.get("markPrice"), positive=True)
        mark_iv = _optional_number(mark.get("markIV"), nonnegative=True)
        bid_iv = _optional_number(mark.get("bidIV"), nonnegative=True)
        ask_iv = _optional_number(mark.get("askIV"), nonnegative=True)
        greeks = {
            "delta": _optional_number(mark.get("delta")),
            "gamma": _optional_number(mark.get("gamma")),
            "theta": _optional_number(mark.get("theta")),
            "vega": _optional_number(mark.get("vega")),
        }
        mark_status = (
            "available" if mark_price is not None and mark_iv is not None
            and all(value is not None for value in greeks.values())
            else "partial" if mark_price is not None else "unavailable"
        )
        output.append({
            **contract,
            "moneyness_pct": (
                round((contract["strike_price"] / index_price - 1.0) * 100.0, 6)
                if index_price is not None else None
            ),
            "mark_price": mark_price,
            "mark_iv": mark_iv,
            "mark_iv_pct": round(mark_iv * 100.0, 6) if mark_iv is not None else None,
            "bid_iv": bid_iv,
            "bid_iv_pct": round(bid_iv * 100.0, 6) if bid_iv is not None else None,
            "ask_iv": ask_iv,
            "ask_iv_pct": round(ask_iv * 100.0, 6) if ask_iv is not None else None,
            **greeks,
            "mark_status": mark_status,
        })

    if not output:
        raise OptionsDataError("Não foi possível selecionar contratos ativos para análise.")
    marks_complete = all(item["mark_status"] == "available" for item in output)
    status = "available" if index_price is not None and marks_complete else "partial"
    limitations = [
        "A amostra contém até 18 contratos próximos do dinheiro nas três expirações mais próximas; não representa toda a cadeia.",
        "IV e Greeks são estimativas da fonte e dependem de modelo, liquidez e qualidade das cotações.",
        "Não há cálculo de payoff, margem, risco máximo ou recomendação de compra/venda nesta consulta.",
        "O preço de índice do subjacente e os contratos de opções pertencem a mercados distintos do Spot e dos USD-M Futures.",
        "Não foram consultados posições, saldo, ordens, margem ou dados privados da conta.",
    ]
    if index_price is None:
        limitations.append("Sem preço de índice, a seleção usa a mediana dos strikes listados como aproximação; não representa ATM confirmado.")
    if errors:
        limitations.append("Uma ou mais fontes públicas falharam: " + " | ".join(errors))
    return {
        "status": status,
        "underlying": underlying,
        "market": "Binance Options",
        "source": "Binance Options public market-data API",
        "observed_at": now.isoformat(),
        "underlying_index_price": index_price,
        "underlying_index_time": index_time,
        "active_contract_count": len(active),
        "selected_contract_count": len(output),
        "selection_basis": selection_basis,
        "selected_expiries": [
            datetime.fromtimestamp(value / 1000, timezone.utc).isoformat()
            for value in expiry_dates
        ],
        "contracts": output,
        "limitations": limitations,
        "execution": "disabled",
    }
