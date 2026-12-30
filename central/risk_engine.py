"""Conservative, read-only position sizing for simulated long Spot trades.

This module calculates a hypothetical quantity from explicit user inputs. It
never reads account balances, changes limits, or submits broker orders.
"""
from __future__ import annotations

from math import floor, isfinite
from typing import Any


def _number(data: dict[str, Any], key: str, *, minimum: float | None = None,
            maximum: float | None = None) -> float:
    try:
        value = float(data[key])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"{key} é obrigatório e deve ser numérico.") from exc
    if not isfinite(value):
        raise ValueError(f"{key} deve ser finito.")
    if minimum is not None and value < minimum:
        raise ValueError(f"{key} deve ser maior ou igual a {minimum}.")
    if maximum is not None and value > maximum:
        raise ValueError(f"{key} deve ser menor ou igual a {maximum}.")
    return value


def calculate_long_spot_size(data: dict[str, Any]) -> dict[str, Any]:
    """Calculate a long Spot simulation size under per-trade, exposure and daily caps.

    Required inputs are explicit: simulated equity, risk percentage, entry,
    stop, target, fee, slippage and full quoted-spread assumptions, current
    exposure, max exposure percentage, daily loss used and daily loss cap.
    Quantity is rounded down to 8 decimal places so rounding cannot exceed the
    calculated risk budget. This is not an exchange lot-size validator.
    """
    equity = _number(data, "equity", minimum=0.00000001)
    risk_pct = _number(data, "risk_pct", minimum=0.01, maximum=100)
    entry = _number(data, "entry_price", minimum=0.00000001)
    stop = _number(data, "stop_price", minimum=0.00000001)
    target = _number(data, "target_price", minimum=0.00000001)
    fee_bps = _number(data, "fee_bps", minimum=0, maximum=1000)
    slippage_bps = _number(data, "slippage_bps", minimum=0, maximum=1000)
    spread_bps = _number(data, "spread_bps", minimum=0, maximum=1000)
    current_exposure = _number(data, "current_exposure", minimum=0)
    max_exposure_pct = _number(data, "max_exposure_pct", minimum=0, maximum=100)
    daily_loss_used = _number(data, "daily_loss_used", minimum=0)
    max_daily_loss_pct = _number(data, "max_daily_loss_pct", minimum=0, maximum=100)

    if not stop < entry < target:
        raise ValueError("Para posição long, stop < entrada < alvo é obrigatório.")

    fee = fee_bps / 10_000
    slip = slippage_bps / 10_000
    half_spread = spread_bps / 20_000
    effective_entry = entry * (1 + slip + half_spread)
    effective_stop = stop * (1 - slip - half_spread)
    effective_target = target * (1 - slip - half_spread)

    # Include entry and stop-exit fees in the loss per unit.
    entry_cost = effective_entry * (1 + fee)
    stop_proceeds = effective_stop * (1 - fee)
    risk_per_unit = entry_cost - stop_proceeds
    if not isfinite(risk_per_unit) or risk_per_unit <= 0:
        raise ValueError("Custos e preços não produzem risco unitário válido.")

    # Net reward must remain positive after estimated entry/exit costs.
    reward_per_unit = effective_target * (1 - fee) - entry_cost
    net_reward_positive = isfinite(reward_per_unit) and reward_per_unit > 0
    risk_budget_requested = equity * risk_pct / 100
    daily_loss_limit = equity * max_daily_loss_pct / 100
    daily_loss_remaining = max(0.0, daily_loss_limit - daily_loss_used)
    risk_budget = min(risk_budget_requested, daily_loss_remaining)

    exposure_limit = equity * max_exposure_pct / 100
    exposure_remaining = max(0.0, exposure_limit - current_exposure)
    quantity_by_risk = risk_budget / risk_per_unit if risk_budget > 0 and net_reward_positive else 0.0
    quantity_by_exposure = exposure_remaining / effective_entry if exposure_remaining > 0 else 0.0
    raw_quantity = min(quantity_by_risk, quantity_by_exposure)
    quantity = floor(raw_quantity * 100_000_000) / 100_000_000

    estimated_risk = quantity * risk_per_unit
    estimated_notional = quantity * effective_entry
    estimated_reward = quantity * reward_per_unit
    rr = reward_per_unit / risk_per_unit if net_reward_positive else None

    if quantity <= 0:
        if daily_loss_remaining <= 0:
            limiting_factor = "daily_loss_limit"
        elif not net_reward_positive:
            limiting_factor = "non_positive_net_reward"
        else:
            limiting_factor = "exposure_limit"
    elif quantity_by_risk <= quantity_by_exposure:
        limiting_factor = "risk_budget"
    else:
        limiting_factor = "exposure_limit"

    return {
        "mode": "simulation_only",
        "side": "long",
        "quantity": quantity,
        "effective_entry_price": round(effective_entry, 10),
        "effective_stop_price": round(effective_stop, 10),
        "effective_target_price": round(effective_target, 10),
        "quoted_spread_bps": spread_bps,
        "estimated_notional": round(estimated_notional, 8),
        "risk_budget_requested": round(risk_budget_requested, 8),
        "daily_loss_limit": round(daily_loss_limit, 8),
        "daily_loss_remaining": round(daily_loss_remaining, 8),
        "risk_budget_applied": round(risk_budget, 8),
        "risk_per_unit_including_costs": round(risk_per_unit, 10),
        "net_reward_per_unit_including_costs": round(reward_per_unit, 10),
        "net_reward_positive": net_reward_positive,
        "estimated_loss_at_stop": round(estimated_risk, 8),
        "estimated_reward_at_target": round(estimated_reward, 8),
        "risk_reward_net": round(rr, 6) if rr is not None else None,
        "exposure_limit": round(exposure_limit, 8),
        "exposure_remaining": round(exposure_remaining, 8),
        "limiting_factor": limiting_factor,
        "within_limits": quantity > 0 and net_reward_positive
            and estimated_risk <= risk_budget + 1e-8
            and estimated_notional <= exposure_remaining + 1e-8,
        "order_execution": "disabled",
        "limitations": [
            "Cálculo hipotético long Spot; não consulta saldo nem posições reais.",
            "Taxas, slippage e spread são premissas informadas, não custos garantidos.",
            "Spread informado representa a largura total bid-ask; o modelo aplica metade na entrada e metade na saída.",
            "Preço de referência é tratado como mid/indicativo antes do spread; não informe spread novamente se o preço já for ask/bid executável.",
            "Quantidade é truncada a 8 casas; regras de lote, notional mínimo e filtros da corretora ainda precisam ser validados.",
            "Não contempla gaps, liquidez, impacto de mercado, funding, margem ou liquidação.",
            "Não envia, prepara nem aprova ordens.",
        ],
    }
