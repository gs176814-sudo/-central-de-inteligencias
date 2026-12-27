"""Virtual long-only spot trades; never connects to an exchange order endpoint."""
from __future__ import annotations

from math import isfinite
from typing import Any
import re

_SYMBOL = re.compile(r"^[A-Z0-9]{5,20}$")


def open_paper_trade(data: dict[str, Any]) -> dict[str, Any]:
    symbol = str(data.get("symbol", "")).strip().upper()
    try:
        entry = float(data.get("entry_price"))
        quantity = float(data.get("quantity"))
        fee_bps = float(data.get("fee_bps", 10))
    except (TypeError, ValueError) as exc:
        raise ValueError("Preço, quantidade ou taxa inválidos.") from exc
    if not _SYMBOL.fullmatch(symbol):
        raise ValueError("Símbolo inválido.")
    if not all(isfinite(x) for x in (entry, quantity, fee_bps)):
        raise ValueError("Os valores devem ser finitos.")
    if entry <= 0 or quantity <= 0 or not 0 <= fee_bps <= 100:
        raise ValueError("Preço e quantidade devem ser positivos; taxa entre 0 e 100 bps.")
    return {
        "kind": "paper_trade",
        "symbol": symbol,
        "side": "long",
        "entry_price": entry,
        "quantity": quantity,
        "fee_bps": fee_bps,
        "entry_notional": round(entry * quantity, 8),
        "entry_fee": round(entry * quantity * fee_bps / 10000, 8),
        "status": "open",
        "exit_price": None,
        "gross_pnl": None,
        "net_pnl": None,
        "return_pct": None,
        "closed_at": None,
    }


def close_paper_trade(trade: dict[str, Any], exit_price: float) -> dict[str, Any]:
    if trade.get("kind") != "paper_trade" or trade.get("status") != "open":
        raise ValueError("Operação simulada inexistente ou já encerrada.")
    try:
        price = float(exit_price)
        entry = float(trade["entry_price"])
        quantity = float(trade["quantity"])
        fee_bps = float(trade["fee_bps"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ValueError("Preço de encerramento inválido.") from exc
    if not isfinite(price) or price <= 0:
        raise ValueError("Preço de encerramento deve ser positivo e finito.")
    gross = (price - entry) * quantity
    exit_fee = price * quantity * fee_bps / 10000
    entry_fee = entry * quantity * fee_bps / 10000
    net = gross - entry_fee - exit_fee
    updated = dict(trade)
    updated.update({
        "status": "closed",
        "exit_price": price,
        "gross_pnl": round(gross, 8),
        "exit_fee": round(exit_fee, 8),
        "net_pnl": round(net, 8),
        "return_pct": round(net / (entry * quantity) * 100, 6),
    })
    return updated


def summarize_paper_trades(trades: list[dict[str, Any]]) -> dict[str, Any]:
    valid = [x for x in trades if x.get("kind") == "paper_trade"]
    closed = [x for x in valid if x.get("status") == "closed"]
    net = sum(float(x.get("net_pnl") or 0) for x in closed)
    wins = sum(float(x.get("net_pnl") or 0) > 0 for x in closed)
    return {
        "total": len(valid),
        "open": sum(x.get("status") == "open" for x in valid),
        "closed": len(closed),
        "net_pnl": round(net, 8),
        "win_rate_pct": round(wins / len(closed) * 100, 2) if closed else None,
        "warning": "Resultados virtuais, dependentes dos preços informados; não representam execução real.",
    }
