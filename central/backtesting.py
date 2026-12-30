"""Leakage-aware historical backtest for a simple long-only SMA regime.

Signals are evaluated on a candle close and executed at the next candle open.
OHLC is treated as a mid/indicative proxy because historical bid-ask data is unavailable.
This is an educational simulation, not a live strategy or a performance promise.
"""
from __future__ import annotations

from math import isfinite
from typing import Any


def _sma(values: list[float], period: int, end: int) -> float:
    return sum(values[end - period + 1:end + 1]) / period


def run_sma_backtest(
    candles: list[list], initial_capital: float = 1000.0,
    fee_bps: float = 10.0, slippage_bps: float = 5.0, spread_bps: float = 0.0,
) -> dict[str, Any]:
    if not isinstance(candles, list) or len(candles) < 60 or len(candles) > 500:
        raise ValueError("Backtest exige entre 60 e 500 candles.")
    if not isfinite(initial_capital) or initial_capital <= 0:
        raise ValueError("Capital inicial deve ser positivo.")
    if not isfinite(fee_bps) or not 0 <= fee_bps <= 100:
        raise ValueError("Taxa deve ficar entre 0 e 100 pontos-base.")
    if not isfinite(slippage_bps) or not 0 <= slippage_bps <= 100:
        raise ValueError("Slippage deve ficar entre 0 e 100 pontos-base.")
    if not isfinite(spread_bps) or not 0 <= spread_bps <= 1000:
        raise ValueError("Spread total deve ficar entre 0 e 1000 pontos-base.")

    try:
        opens = [float(row[1]) for row in candles]
        highs = [float(row[2]) for row in candles]
        lows = [float(row[3]) for row in candles]
        closes = [float(row[4]) for row in candles]
        volumes = [float(row[5]) for row in candles]
        times = [int(row[0]) for row in candles]
    except (IndexError, TypeError, ValueError) as exc:
        raise ValueError("Candles em formato inválido para backtest.") from exc
    if any(not isfinite(x) or x <= 0 for x in opens + highs + lows + closes):
        raise ValueError("Candles contêm preços inválidos.")
    if any(not isfinite(x) or x < 0 for x in volumes):
        raise ValueError("Candles contêm volume inválido.")
    for i, (open_price, high, low, close) in enumerate(zip(opens, highs, lows, closes)):
        if high < max(open_price, close) or low > min(open_price, close) or high < low:
            raise ValueError(f"Candle {i} contém OHLC inconsistente.")
    if any(times[i] >= times[i + 1] for i in range(len(times) - 1)):
        raise ValueError("Candles devem estar em ordem cronológica estrita.")

    half_spread_bps = spread_bps / 2
    cost_rate = (fee_bps + slippage_bps + half_spread_bps) / 10000.0
    cash = float(initial_capital)
    quantity = 0.0
    entry = None
    entry_time = None
    trades = []
    equity_curve = []
    peak = initial_capital
    max_drawdown = 0.0

    # A signal at close[i] is executed only at open[i+1].
    for i in range(50, len(candles) - 1):
        fast = _sma(closes, 20, i)
        slow = _sma(closes, 50, i)
        bullish = closes[i] > fast > slow
        if quantity == 0 and bullish:
            execution = opens[i + 1] * (1 + cost_rate)
            quantity = cash / execution
            entry = execution
            entry_time = times[i + 1]
            cash = 0.0
        elif quantity > 0 and not bullish:
            execution = opens[i + 1] * (1 - cost_rate)
            proceeds = quantity * execution
            trades.append({
                "entry_time_ms": entry_time,
                "exit_time_ms": times[i + 1],
                "entry_price_including_costs": round(entry, 8),
                "exit_price_after_costs": round(execution, 8),
                "return_pct": round((execution / entry - 1) * 100, 6),
                "net_pnl": round(proceeds - (entry * quantity), 8),
            })
            cash = proceeds
            quantity = 0.0
            entry = None
            entry_time = None
        equity = cash + quantity * closes[i + 1]
        peak = max(peak, equity)
        if peak > 0:
            max_drawdown = max(max_drawdown, (peak - equity) / peak)
        equity_curve.append({"time_ms": times[i + 1], "equity": round(equity, 8)})

    if quantity > 0:
        execution = closes[-1] * (1 - cost_rate)
        proceeds = quantity * execution
        trades.append({
            "entry_time_ms": entry_time,
            "exit_time_ms": times[-1],
            "entry_price_including_costs": round(entry, 8),
            "exit_price_after_costs": round(execution, 8),
            "return_pct": round((execution / entry - 1) * 100, 6),
            "net_pnl": round(proceeds - (entry * quantity), 8),
        })
        cash = proceeds
        quantity = 0.0
        # Preserve the final mark-to-market point and append a separate
        # realized-equity point so the curve exposes the liquidation cost.
        equity_curve.append({
            "time_ms": times[-1],
            "equity": round(cash, 8),
            "phase": "realized_after_final_liquidation",
        })
        peak = max(peak, cash)
        if peak > 0:
            max_drawdown = max(max_drawdown, (peak - cash) / peak)

    final_equity = cash
    wins = sum(t["return_pct"] > 0 for t in trades)
    gross_profit = sum(max(t["net_pnl"], 0) for t in trades)
    gross_loss = abs(sum(min(t["net_pnl"], 0) for t in trades))
    # Compare both approaches over the same available simulation window.
    # The first strategy decision is made at close[50] and can execute at open[51].
    benchmark_start_index = 51
    buy_hold_entry = opens[benchmark_start_index] * (1 + cost_rate)
    buy_hold_exit = closes[-1] * (1 - cost_rate)
    buy_hold_equity = initial_capital / buy_hold_entry * buy_hold_exit
    return {
        "strategy": "SMA20/SMA50 regime long-only",
        "execution_model": "Sinal no fechamento; execução na abertura do candle seguinte; encerramento final no último fechamento.",
        "symbol": None,
        "candles": len(candles),
        "initial_capital": round(initial_capital, 8),
        "final_equity": round(final_equity, 8),
        "net_return_pct": round((final_equity / initial_capital - 1) * 100, 6),
        "buy_hold_return_pct": round((buy_hold_equity / initial_capital - 1) * 100, 6),
        "benchmark_start_time_ms": times[benchmark_start_index],
        "max_drawdown_pct": round(max_drawdown * 100, 6),
        "trades": len(trades),
        "win_rate_pct": round(wins / len(trades) * 100, 2) if trades else None,
        "profit_factor": round(gross_profit / gross_loss, 4) if gross_loss else (None if not gross_profit else "infinite"),
        "fees_bps_per_side": fee_bps,
        "slippage_bps_per_side": slippage_bps,
        "quoted_spread_bps": spread_bps,
        "spread_model": "OHLC tratado como preço mid/indicativo; metade do spread total aplicada em cada lado. Spread histórico não disponível.",
        "trade_history": trades[-50:],
        "equity_curve": equity_curve,
        "limitations": [
            "Backtest simples e long-only; sem margem, funding, liquidação ou ordens parciais.",
            "Taxas, slippage e spread são parâmetros assumidos pelo usuário, não custos históricos observados.",
            "OHLC é usado como proxy mid/indicativo; metade do spread total informado é aplicada na entrada e na saída. Não há spread histórico bid-ask.",
            "Não inclui profundidade, impacto de mercado ou latência.",
            "A amostra pode sofrer viés de seleção e não garante desempenho futuro.",
            "Não foi feita otimização nem validação fora da amostra; não usar como sinal operacional.",
        ],
    }
