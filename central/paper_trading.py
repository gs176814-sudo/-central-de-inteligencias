"""Auditable virtual long-only trades; never connects to exchange order endpoints."""
from __future__ import annotations

from datetime import datetime, timezone
from math import isfinite
from typing import Any
import re

_SYMBOL = re.compile(r"^[A-Z0-9]{5,20}$")
_INTERVAL = re.compile(r"^(1m|3m|5m|15m|30m|1h|2h|4h|6h|8h|12h|1d|3d|1w|1M)$")


def _positive_number(value: Any, label: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} inválido.") from exc
    if not isfinite(number) or number <= 0:
        raise ValueError(f"{label} deve ser positivo e finito.")
    return number


def _timestamp(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} é obrigatório.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{label} deve ser uma data ISO 8601 válida.") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{label} deve conter fuso horário.")
    return parsed.isoformat()


def open_paper_trade(data: dict[str, Any]) -> dict[str, Any]:
    symbol = str(data.get("symbol", "")).strip().upper()
    entry_reference = _positive_number(data.get("entry_price"), "Preço de entrada")
    quantity = _positive_number(data.get("quantity"), "Quantidade")
    try:
        fee_bps = float(data.get("fee_bps", 10))
        slippage_bps = float(data.get("slippage_bps", 0))
        spread_bps = float(data.get("spread_bps", 0))
    except (TypeError, ValueError) as exc:
        raise ValueError("Taxa ou slippage inválidos.") from exc
    if not _SYMBOL.fullmatch(symbol):
        raise ValueError("Símbolo inválido.")
    if not all(isfinite(x) for x in (fee_bps, slippage_bps, spread_bps)):
        raise ValueError("Taxas devem ser finitas.")
    if not 0 <= fee_bps <= 100 or not 0 <= slippage_bps <= 100 or not 0 <= spread_bps <= 1000:
        raise ValueError("Taxa e slippage devem ficar entre 0 e 100 bps; spread entre 0 e 1000 bps.")

    stop = _positive_number(data["stop_price"], "Stop") if data.get("stop_price") is not None else None
    target = _positive_number(data["target_price"], "Alvo") if data.get("target_price") is not None else None
    if (stop is None) != (target is None):
        raise ValueError("Stop e alvo devem ser informados em conjunto.")
    if stop is not None and not (stop < entry_reference < target):
        raise ValueError("Para posição long, o stop deve ficar abaixo da entrada e o alvo acima.")

    source = str(data.get("source", "")).strip()
    interval = str(data.get("interval", "")).strip()
    thesis = str(data.get("thesis", "")).strip()
    invalidation = str(data.get("invalidation", "")).strip()
    observed_at = _timestamp(data["observed_at"], "Horário da cotação") if data.get("observed_at") else None
    if interval and not _INTERVAL.fullmatch(interval):
        raise ValueError("Timeframe inválido.")
    if len(source) > 160 or len(thesis) > 2000 or len(invalidation) > 1000:
        raise ValueError("Metadados excedem o tamanho permitido.")

    half_spread = spread_bps / 20000
    entry = entry_reference * (1 + slippage_bps / 10000 + half_spread)
    notional = entry * quantity
    stop_effective = stop * (1 - slippage_bps / 10000 - half_spread) if stop is not None else None
    target_effective = target * (1 - slippage_bps / 10000 - half_spread) if target is not None else None
    if target_effective is not None and target_effective * (1 - fee_bps / 10000) <= entry * (1 + fee_bps / 10000):
        raise ValueError("Taxas, spread e slippage eliminam a recompensa líquida no alvo.")
    if stop_effective is not None and stop_effective <= 0:
        raise ValueError("Spread e slippage tornam o stop efetivo inválido.")
    risk_per_unit = max(entry - stop_effective, 0) if stop_effective is not None else None
    origin = str(data.get("origin") or "manual_unlinked")
    if origin not in {"manual_unlinked", "approved_proposal"}:
        raise ValueError("Origem da operação simulada inválida.")
    proposal_id = data.get("proposal_id")
    proposal_hash = data.get("proposal_hash")
    if origin == "approved_proposal":
        if not isinstance(proposal_id, str) or not proposal_id or not isinstance(proposal_hash, str) or len(proposal_hash) != 64:
            raise ValueError("Vínculo da proposta aprovada incompleto.")
    return {
        "kind": "paper_trade", "symbol": symbol, "side": "long",
        "origin": origin, "proposal_id": proposal_id if origin == "approved_proposal" else None,
        "proposal_hash": proposal_hash if origin == "approved_proposal" else None,
        "risk_sizing": data.get("risk_sizing") if origin == "approved_proposal" else None,
        "price_at_creation": data.get("price_at_creation") if origin == "approved_proposal" else None,
        "price_drift_from_approval_pct": data.get("price_drift_from_approval_pct") if origin == "approved_proposal" else None,
        "entry_reference_price": entry_reference, "entry_price": entry,
        "quantity": quantity, "fee_bps": fee_bps, "slippage_bps": slippage_bps,
        "spread_bps": spread_bps,
        "spread_model": "Preço de referência tratado como mid/indicativo; spread total bid-ask dividido em meia-spread na entrada e na saída. No encerramento automático, o snapshot público só substitui o spread de entrada se o recebimento local ocorrer entre 5s antes e 30s depois do fechamento do candle gatilho; fora dessa janela, o fallback de entrada é registrado.",
        "entry_notional": round(notional, 8),
        "entry_fee": round(notional * fee_bps / 10000, 8),
        "source": source or None, "observed_at": observed_at,
        "interval": interval or None, "thesis": thesis or None,
        "invalidation": invalidation or None, "stop_price": stop,
        "target_price": target,
        "risk_amount": round(
            risk_per_unit * quantity
            + (notional * fee_bps / 10000)
            + (stop_effective * quantity * fee_bps / 10000), 8
        ) if risk_per_unit is not None else None,
        "status": "open", "exit_reference_price": None, "exit_price": None,
        "exit_source": None, "exit_observed_at": None,
        "gross_pnl": None, "net_pnl": None, "return_pct": None, "r_multiple": None,
        "closed_at": None,
    }


def evaluate_stop_target(
    trade: dict[str, Any], candles: list[list], created_at: str | None = None,
) -> dict[str, Any]:
    """Find the first closed candle after entry that touched a long stop/target.

    Only candles that started after the position was persisted are eligible;
    the entry candle is ignored because its OHLC may include pre-entry movement.
    If both levels are touched in one candle, assume the stop filled first.
    """
    if trade.get("status") != "open" or trade.get("side", "long") != "long":
        return {"status": "not_monitorable", "reason": "unsupported_position"}
    stop = trade.get("stop_price")
    target = trade.get("target_price")
    if stop is None or target is None:
        return {"status": "not_monitorable", "reason": "missing_stop_or_target"}
    evidence_time = trade.get("observed_at") or created_at
    if not evidence_time:
        return {"status": "not_monitorable", "reason": "missing_entry_timestamp"}
    opened = datetime.fromisoformat(_timestamp(evidence_time, "Horário da cotação"))
    if created_at:
        created = datetime.fromisoformat(_timestamp(created_at, "Criação da operação"))
        opened = max(opened, created)
    opened_ms = int(opened.timestamp() * 1000)
    if not candles:
        return {"status": "no_new_candle"}
    try:
        first_open_ms = int(candles[0][0])
        parsed = [
            {
                "open_time": int(row[0]), "open": _positive_number(row[1], "Abertura"),
                "high": _positive_number(row[2], "Máxima"),
                "low": _positive_number(row[3], "Mínima"),
                "close": _positive_number(row[4], "Fechamento"),
                "close_time": int(row[6]),
            }
            for row in candles
        ]
    except (IndexError, TypeError, ValueError) as exc:
        raise ValueError("Candles inválidos para monitoramento.") from exc
    if any(row["low"] > min(row["open"], row["close"])
           or row["high"] < max(row["open"], row["close"])
           or row["low"] > row["high"]
           or row["close_time"] <= row["open_time"]
           for row in parsed):
        raise ValueError("Candles inconsistentes para monitoramento.")
    if any(parsed[i]["open_time"] >= parsed[i + 1]["open_time"]
           for i in range(len(parsed) - 1)):
        raise ValueError("Candles fora de ordem cronológica.")
    if opened_ms < first_open_ms:
        return {"status": "data_gap", "reason": "entry_older_than_available_candles"}
    eligible = [row for row in parsed if row["open_time"] >= opened_ms and row["close_time"] > opened_ms]
    for candle in eligible:
        stop_hit = candle["low"] <= float(stop)
        target_hit = candle["high"] >= float(target)
        if not stop_hit and not target_hit:
            continue
        if stop_hit:
            # A gap below the stop is filled at the candle open, not at the
            # more favorable stop level. If both levels hit, stop wins.
            reference = min(float(stop), candle["open"])
            reason = "stop_loss"
        else:
            # Do not assume price improvement on a favorable gap.
            reference = float(target)
            reason = "take_profit"
        close_time = datetime.fromtimestamp(
            candle["close_time"] / 1000, timezone.utc
        ).isoformat()
        return {
            "status": "triggered", "exit_price": reference,
            "exit_reason": reason, "trigger_price": float(stop if stop_hit else target),
            "trigger_candle": candle, "exit_observed_at": close_time,
        }
    return {"status": "no_trigger", "checked_candles": len(eligible)}



def resolve_automatic_exit_spread(
    order_book: dict[str, Any] | None, trigger_observed_at: str,
) -> dict[str, Any]:
    """Use a near-trigger public book snapshot, otherwise preserve entry-spread fallback.

    Binance depth snapshots do not carry an exchange event timestamp here;
    observed_at is local receipt time. This is not historical bid/ask data.
    """
    if not isinstance(order_book, dict):
        return {
            "exit_spread_bps": None,
            "exit_spread_source": "entry_spread_fallback_order_book_unavailable",
            "exit_spread_observed_at": None,
            "exit_spread_observed_at_source": None,
            "exit_spread_lag_seconds": None,
        }
    try:
        observed_at = _timestamp(order_book.get("observed_at"), "Horário do livro de ofertas")
        trigger_at = _timestamp(trigger_observed_at, "Horário do candle gatilho")
        observed_dt = datetime.fromisoformat(observed_at)
        trigger_dt = datetime.fromisoformat(trigger_at)
        lag_seconds = (observed_dt - trigger_dt).total_seconds()
        spread_bps = float(order_book["spread_bps"])
        if not isfinite(spread_bps) or not 0 <= spread_bps <= 1000:
            raise ValueError("Spread do livro fora dos limites.")
        observed_source = str(order_book.get("observed_at_source") or "unknown").strip() or "unknown"
        if len(observed_source) > 80:
            raise ValueError("Origem do horário do livro excede o limite.")
        if not isfinite(lag_seconds) or lag_seconds < -5 or lag_seconds > 30:
            return {
                "exit_spread_bps": None,
                "exit_spread_source": "entry_spread_fallback_snapshot_outside_trigger_window",
                "exit_spread_observed_at": observed_at,
                "exit_spread_observed_at_source": observed_source,
                "exit_spread_lag_seconds": round(lag_seconds, 3),
            }
        return {
            "exit_spread_bps": spread_bps,
            "exit_spread_source": "Binance Spot public order book at automatic monitor; local receipt within -5/+30s of trigger candle close",
            "exit_spread_observed_at": observed_at,
            "exit_spread_observed_at_source": observed_source,
            "exit_spread_lag_seconds": round(lag_seconds, 3),
        }
    except (KeyError, TypeError, ValueError, OverflowError):
        return {
            "exit_spread_bps": None,
            "exit_spread_source": "entry_spread_fallback_invalid_order_book_snapshot",
            "exit_spread_observed_at": None,
            "exit_spread_observed_at_source": None,
            "exit_spread_lag_seconds": None,
        }



def close_paper_trade(
    trade: dict[str, Any], exit_price: float,
    exit_source: str | None = None, exit_observed_at: str | None = None,
    exit_reason: str | None = None, trigger_candle: dict[str, Any] | None = None,
    exit_spread_bps: float | None = None,
    exit_spread_source: str | None = None,
    exit_spread_observed_at: str | None = None,
    exit_spread_observed_at_source: str | None = None,
    exit_spread_lag_seconds: float | None = None,
) -> dict[str, Any]:
    if trade.get("kind") != "paper_trade" or trade.get("status") != "open":
        raise ValueError("Operação simulada inexistente ou já encerrada.")
    reference = _positive_number(exit_price, "Preço de encerramento")
    if isinstance(exit_spread_bps, bool) or isinstance(exit_spread_lag_seconds, bool):
        raise ValueError("Spread ou defasagem de saída inválidos.")
    try:
        exit_spread_lag = float(exit_spread_lag_seconds) if exit_spread_lag_seconds is not None else None
        if exit_spread_lag is not None and (
            not isfinite(exit_spread_lag) or abs(exit_spread_lag) > 10 * 365 * 24 * 60 * 60
        ):
            raise ValueError("Defasagem do snapshot fora dos limites.")
        if (
            exit_spread_bps is not None and exit_spread_lag is not None
            and not -5 <= exit_spread_lag <= 30
        ):
            raise ValueError("Não é permitido aplicar spread de snapshot fora da janela do candle gatilho.")
        exit_spread_time_source = (
            str(exit_spread_observed_at_source).strip()
            if exit_spread_observed_at_source is not None else None
        )
        if exit_spread_time_source is not None and len(exit_spread_time_source) > 80:
            raise ValueError("Origem do horário do snapshot excede o limite.")
        entry = _positive_number(trade["entry_price"], "Preço efetivo de entrada")
        quantity = _positive_number(trade["quantity"], "Quantidade")
        fee_bps = float(trade["fee_bps"])
        slippage_bps = float(trade.get("slippage_bps", 0))
        entry_spread_bps = float(trade.get("spread_bps", 0))
        exit_spread = entry_spread_bps if exit_spread_bps is None else float(exit_spread_bps)
    except (TypeError, ValueError, KeyError) as exc:
        raise ValueError("Dados da operação inválidos.") from exc
    if not all(isfinite(x) for x in (fee_bps, slippage_bps, entry_spread_bps, exit_spread)):
        raise ValueError("Custos devem ser finitos.")
    if not 0 <= fee_bps <= 100 or not 0 <= slippage_bps <= 100 or not 0 <= entry_spread_bps <= 1000 or not 0 <= exit_spread <= 1000:
        raise ValueError("Custos armazenados fora dos limites permitidos.")
    exit_spread_label = (exit_spread_source or "").strip() or (
        "entry_spread_fallback" if exit_spread_bps is None else "explicit_exit_spread"
    )
    exit_effective = reference * (1 - slippage_bps / 10000 - exit_spread / 20000)
    gross = (exit_effective - entry) * quantity
    exit_fee = exit_effective * quantity * fee_bps / 10000
    entry_fee = entry * quantity * fee_bps / 10000
    net = gross - entry_fee - exit_fee
    risk_amount = trade.get("risk_amount")
    updated = dict(trade)
    updated.update({
        "status": "closed", "exit_reference_price": reference,
        "exit_price": exit_effective, "exit_source": (exit_source or "").strip() or None,
        "exit_observed_at": _timestamp(exit_observed_at, "Horário de saída") if exit_observed_at else None,
        "entry_spread_bps": round(entry_spread_bps, 6),
        "exit_spread_bps": round(exit_spread, 6),
        "exit_spread_source": exit_spread_label,
        "exit_spread_observed_at": (
            _timestamp(exit_spread_observed_at, "Horário da cotação de spread")
            if exit_spread_observed_at else None
        ),
        "exit_spread_observed_at_source": exit_spread_time_source,
        "exit_spread_lag_seconds": round(exit_spread_lag, 3) if exit_spread_lag is not None else None,
        "gross_pnl": round(gross, 8), "exit_fee": round(exit_fee, 8),
        "exit_reason": exit_reason, "trigger_candle": trigger_candle,
        "net_pnl": round(net, 8),
        "return_pct": round(net / (entry * quantity) * 100, 6),
        "r_multiple": round(net / float(risk_amount), 6) if risk_amount and float(risk_amount) > 0 else None,
        "closed_at": datetime.now(timezone.utc).isoformat(),
    })
    return updated


def summarize_paper_trades(trades: list[dict[str, Any]]) -> dict[str, Any]:
    valid = [x for x in trades if x.get("kind") == "paper_trade"]
    closed = sorted(
        [x for x in valid if x.get("status") == "closed"],
        key=lambda x: x.get("closed_at") or x.get("created_at") or "",
    )
    pnls = [float(x.get("net_pnl") or 0) for x in closed]
    net = sum(pnls)
    wins = [x for x in pnls if x > 0]
    losses = [x for x in pnls if x < 0]
    gross_profit, gross_loss = sum(wins), abs(sum(losses))
    equity = peak = max_drawdown = 0.0
    for pnl in pnls:
        equity += pnl
        peak = max(peak, equity)
        max_drawdown = max(max_drawdown, peak - equity)
    r_values = [float(x["r_multiple"]) for x in closed if x.get("r_multiple") is not None]
    return {
        "total": len(valid), "open": sum(x.get("status") == "open" for x in valid),
        "closed": len(closed), "net_pnl": round(net, 8),
        "win_rate_pct": round(len(wins) / len(closed) * 100, 2) if closed else None,
        "profit_factor": round(gross_profit / gross_loss, 6) if gross_loss else None,
        "profit_factor_status": "calculated" if gross_loss else ("no_losses_yet" if wins else "not_available"),
        "expectancy_per_trade": round(net / len(closed), 8) if closed else None,
        "max_drawdown": round(max_drawdown, 8),
        "average_r_multiple": round(sum(r_values) / len(r_values), 6) if r_values else None,
        "warning": "Resultados virtuais; custos estimados e preços informados não garantem execução real.",
    }
