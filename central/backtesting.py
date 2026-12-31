"""Leakage-aware historical backtest for a simple long-only SMA regime.

Signals are evaluated on a candle close and executed at the next candle open.
OHLC is treated as a mid/indicative proxy because historical bid-ask data is unavailable.
This is an educational simulation, not a live strategy or a performance promise.
"""
from __future__ import annotations

from math import isfinite, sqrt
from statistics import median
from typing import Any


def _sma(values: list[float], period: int, end: int) -> float:
    return sum(values[end - period + 1:end + 1]) / period


def _newey_west_oos_diagnostics(
    folds: list[dict[str, Any]], total_oos_trades: int,
) -> dict[str, Any]:
    """Exploratory HAC interval for sequential, non-overlapping OOS fold returns.

    This is a diagnostic only: it does not correct parameter-selection multiplicity,
    non-stationarity, regime changes, or all dependence induced by strategy selection.
    """
    returns = [float(fold["out_of_sample_net_return_pct"]) for fold in folds]
    if not returns or not all(isfinite(value) for value in returns):
        return {
            "status": "invalid_or_missing_oos_returns",
            "n_folds": len(returns),
            "total_oos_trades": total_oos_trades,
            "hac_ci95_pct": None,
        }

    n = len(returns)
    mean_return = sum(returns) / n
    positive_folds = sum(value > 0 for value in returns)
    result: dict[str, Any] = {
        "status": "insufficient_sample",
        "n_folds": n,
        "total_oos_trades": total_oos_trades,
        "mean_fold_return_pct": round(mean_return, 6),
        "median_fold_return_pct": round(median(returns), 6),
        "positive_fold_count": positive_folds,
        "positive_fold_rate_pct": round(positive_folds / n * 100, 6),
        "minimum_requirements": {"oos_folds": 20, "oos_trades": 30},
        "hac_lags": None,
        "hac_standard_error_pct": None,
        "hac_t_statistic": None,
        "hac_ci95_pct": None,
        "interpretation": (
            "Diagnóstico exploratório; não estabelece significância, vantagem estatística "
            "ou desempenho futuro."
        ),
    }
    if n < 20 or total_oos_trades < 30:
        return result

    centered = [value - mean_return for value in returns]
    lags = min(n - 1, max(1, int(n ** (1 / 3))))
    long_run_variance = sum(value * value for value in centered) / n
    for lag in range(1, lags + 1):
        covariance = sum(
            centered[index] * centered[index - lag]
            for index in range(lag, n)
        ) / n
        bartlett_weight = 1 - lag / (lags + 1)
        long_run_variance += 2 * bartlett_weight * covariance

    standard_error = sqrt(max(0.0, long_run_variance) / n)
    result["hac_lags"] = lags
    result["hac_standard_error_pct"] = round(standard_error, 8)
    if not isfinite(standard_error) or standard_error <= 0:
        result["status"] = "degenerate_variance"
        return result

    result.update({
        "status": "provisional_hac_diagnostic",
        "hac_t_statistic": round(mean_return / standard_error, 6),
        "hac_ci95_pct": {
            "lower": round(mean_return - 1.96 * standard_error, 6),
            "upper": round(mean_return + 1.96 * standard_error, 6),
        },
    })
    return result


def run_sma_backtest(
    candles: list[list], initial_capital: float = 1000.0,
    fee_bps: float = 10.0, slippage_bps: float = 5.0, spread_bps: float = 0.0,
    fast_period: int = 20, slow_period: int = 50, evaluation_start_index: int = 50,
) -> dict[str, Any]:
    if not isinstance(candles, list) or len(candles) < 60 or len(candles) > 3000:
        raise ValueError("Backtest exige entre 60 e 3000 candles.")
    if not isfinite(initial_capital) or initial_capital <= 0:
        raise ValueError("Capital inicial deve ser positivo.")
    if not isfinite(fee_bps) or not 0 <= fee_bps <= 100:
        raise ValueError("Taxa deve ficar entre 0 e 100 pontos-base.")
    if not isfinite(slippage_bps) or not 0 <= slippage_bps <= 100:
        raise ValueError("Slippage deve ficar entre 0 e 100 pontos-base.")
    if not isfinite(spread_bps) or not 0 <= spread_bps <= 1000:
        raise ValueError("Spread total deve ficar entre 0 e 1000 pontos-base.")
    if (not isinstance(fast_period, int) or isinstance(fast_period, bool)
            or not isinstance(slow_period, int) or isinstance(slow_period, bool)
            or not 2 <= fast_period < slow_period <= 100):
        raise ValueError("Parâmetros SMA inválidos: fast deve ser menor que slow, entre 2 e 100.")
    if (not isinstance(evaluation_start_index, int) or isinstance(evaluation_start_index, bool)
            or evaluation_start_index < 0):
        raise ValueError("Índice inicial da avaliação inválido.")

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

    start_index = max(slow_period, evaluation_start_index)
    if start_index >= len(candles) - 1:
        raise ValueError("A janela de avaliação não contém candles suficientes após o aquecimento SMA.")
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
    for i in range(start_index, len(candles) - 1):
        fast = _sma(closes, fast_period, i)
        slow = _sma(closes, slow_period, i)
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
    benchmark_start_index = start_index + 1
    buy_hold_entry = opens[benchmark_start_index] * (1 + cost_rate)
    buy_hold_exit = closes[-1] * (1 - cost_rate)
    buy_hold_equity = initial_capital / buy_hold_entry * buy_hold_exit
    return {
        "strategy": f"SMA{fast_period}/SMA{slow_period} regime long-only",
        "fast_period": fast_period,
        "slow_period": slow_period,
        "evaluation_start_index": start_index,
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
        "spread_evidence": {
            "status": "assumption_only",
            "observed": False,
            "source": "user_supplied_parameter",
            "entry_spread_bps": spread_bps,
            "exit_spread_bps": spread_bps,
            "note": "O mesmo spread informado é aplicado na entrada e na saída; OHLC não contém bid/ask histórico e não comprova o spread efetivo.",
        },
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



def run_walk_forward_backtest(
    candles: list[list], initial_capital: float = 1000.0,
    fee_bps: float = 10.0, slippage_bps: float = 5.0, spread_bps: float = 0.0,
    train_window: int = 200, test_window: int = 100,
) -> dict[str, Any]:
    """Select parameters on inner validation blocks, then evaluate on a later outer OOS block."""
    if not isinstance(candles, list) or len(candles) > 3000:
        raise ValueError("Walk-forward aceita no máximo 3000 candles.")
    if (not isinstance(train_window, int) or not isinstance(test_window, int)
            or train_window < 200 or test_window < 50):
        raise ValueError("Janela de treino mínima 200 e teste mínima 50 candles.")
    if len(candles) < train_window + test_window:
        raise ValueError("Walk-forward exige pelo menos uma janela completa de treino e teste.")

    fast_candidates = (10, 20, 30)
    slow_candidates = (40, 50, 60)
    inner_initial_train = 100
    inner_validation_window = 50
    folds: list[dict[str, Any]] = []
    compounded_equity = float(initial_capital)
    train_end = train_window

    while train_end + test_window <= len(candles):
        training = candles[:train_end]
        candidates: list[dict[str, Any]] = []
        for fast in fast_candidates:
            for slow in slow_candidates:
                if fast >= slow:
                    continue
                in_sample = run_sma_backtest(
                    training, initial_capital=initial_capital,
                    fee_bps=fee_bps, slippage_bps=slippage_bps,
                    spread_bps=spread_bps, fast_period=fast, slow_period=slow,
                )
                inner_results = []
                for inner_train_end in range(
                    inner_initial_train,
                    train_end - inner_validation_window + 1,
                    inner_validation_window,
                ):
                    inner_test_end = inner_train_end + inner_validation_window
                    inner_result = run_sma_backtest(
                        training[:inner_test_end], initial_capital=initial_capital,
                        fee_bps=fee_bps, slippage_bps=slippage_bps,
                        spread_bps=spread_bps, fast_period=fast, slow_period=slow,
                        evaluation_start_index=inner_train_end - 1,
                    )
                    inner_results.append(inner_result)
                if not inner_results:
                    raise ValueError("Treino não contém blocos suficientes para validação interna.")

                inner_returns = [float(item["net_return_pct"]) for item in inner_results]
                inner_drawdowns = [float(item["max_drawdown_pct"]) for item in inner_results]
                inner_median_return = median(inner_returns)
                inner_mad_return = median(abs(value - inner_median_return) for value in inner_returns)
                # Robust lower score penalizes candidates whose inner-fold returns are unstable.
                robust_score = inner_median_return - 1.4826 * inner_mad_return
                positive_ratio = (
                    sum(value > 0 for value in inner_returns) / len(inner_returns) * 100.0
                )
                candidates.append({
                    **in_sample,
                    "training_validation_folds_count": len(inner_results),
                    "training_validation_median_net_return_pct": inner_median_return,
                    "training_validation_mad_net_return_pct": inner_mad_return,
                    "training_validation_robust_score_pct": robust_score,
                    "training_validation_positive_fold_ratio_pct": positive_ratio,
                    "training_validation_median_drawdown_pct": median(inner_drawdowns),
                    "training_validation_total_trades": sum(
                        int(item["trades"]) for item in inner_results
                    ),
                })

        if not candidates:
            raise ValueError("Nenhuma combinação SMA válida para a janela de treino.")
        selected = max(
            candidates,
            key=lambda item: (
                item["training_validation_robust_score_pct"],
                item["training_validation_positive_fold_ratio_pct"],
                -item["training_validation_median_drawdown_pct"],
                item["training_validation_total_trades"],
            ),
        )

        test_end = train_end + test_window
        out_of_sample = run_sma_backtest(
            candles[:test_end], initial_capital=initial_capital,
            fee_bps=fee_bps, slippage_bps=slippage_bps,
            spread_bps=spread_bps,
            fast_period=selected["fast_period"],
            slow_period=selected["slow_period"],
            evaluation_start_index=train_end - 1,
        )
        compounded_equity *= out_of_sample["final_equity"] / initial_capital
        folds.append({
            "fold": len(folds) + 1,
            "training_candles": train_end,
            "test_candles": test_window,
            "training_end_time_ms": int(training[-1][0]),
            "test_start_time_ms": int(candles[train_end][0]),
            "test_end_time_ms": int(candles[test_end - 1][0]),
            "selected_fast_period": selected["fast_period"],
            "selected_slow_period": selected["slow_period"],
            "training_net_return_pct": selected["net_return_pct"],
            "training_validation_folds_count": selected["training_validation_folds_count"],
            "training_validation_median_net_return_pct": round(
                selected["training_validation_median_net_return_pct"], 6
            ),
            "training_validation_mad_net_return_pct": round(
                selected["training_validation_mad_net_return_pct"], 6
            ),
            "training_validation_robust_score_pct": round(
                selected["training_validation_robust_score_pct"], 6
            ),
            "training_validation_positive_fold_ratio_pct": round(
                selected["training_validation_positive_fold_ratio_pct"], 6
            ),
            "training_validation_median_drawdown_pct": round(
                selected["training_validation_median_drawdown_pct"], 6
            ),
            "training_validation_total_trades": selected["training_validation_total_trades"],
            "out_of_sample_net_return_pct": out_of_sample["net_return_pct"],
            "out_of_sample_buy_hold_return_pct": out_of_sample["buy_hold_return_pct"],
            "out_of_sample_max_drawdown_pct": out_of_sample["max_drawdown_pct"],
            "out_of_sample_trades": out_of_sample["trades"],
        })
        train_end += test_window

    oos_trades = sum(fold["out_of_sample_trades"] for fold in folds)
    evidence_reasons = []
    if len(folds) < 5:
        evidence_reasons.append("Menos de cinco folds OOS; a amostra temporal é insuficiente.")
    if oos_trades < 30:
        evidence_reasons.append("Menos de 30 trades OOS; não há base mínima para uma conclusão de desempenho.")
    evidence_status = "insufficient_oos_evidence" if evidence_reasons else "provisional_oos_evidence"

    return {
        "method": "expanding_window_walk_forward",
        "parameter_selection": (
            "Mediana menos 1,4826 × MAD dos retornos líquidos em blocos internos sequenciais do treino; "
            "desempate por proporção de blocos positivos, mediana do drawdown e trades."
        ),
        "parameter_selection_method": "inner_expanding_validation_median_return",
        "inner_validation_initial_train_candles": inner_initial_train,
        "inner_validation_window_candles": inner_validation_window,
        "initial_capital_per_fold": round(initial_capital, 8),
        "out_of_sample_compounded_final_equity": round(compounded_equity, 8),
        "out_of_sample_compounded_return_pct": round((compounded_equity / initial_capital - 1) * 100, 6),
        "folds_count": len(folds),
        "total_out_of_sample_trades": oos_trades,
        "evidence_status": evidence_status,
        "evidence_reasons": evidence_reasons,
        "conclusion_status": "descriptive_only",
        "statistical_validation": "not_established",
        "statistical_diagnostics": _newey_west_oos_diagnostics(folds, oos_trades),
        "minimum_evidence_requirements": {"oos_folds": 5, "oos_trades": 30},
        "spread_evidence": {
            "status": "assumption_only",
            "observed": False,
            "source": "user_supplied_parameter",
            "entry_spread_bps": spread_bps,
            "exit_spread_bps": spread_bps,
            "note": "Spread constante assumido nos dois lados; não há série histórica bid/ask para validar custos reais de saída.",
        },
        "max_fold_drawdown_pct": round(max(fold["out_of_sample_max_drawdown_pct"] for fold in folds), 6),
        "folds": folds,
        "cost_assumptions": {
            "fee_bps_per_side": fee_bps,
            "slippage_bps_per_side": slippage_bps,
            "quoted_spread_bps": spread_bps,
        },
        "limitations": [
            "Cada fold usa blocos internos sequenciais, todos anteriores ao bloco OOS externo, para selecionar parâmetros.",
            "A mediana e a proporção de blocos positivos reduzem a dependência de um único retorno agregado do treino, mas não eliminam múltiplos testes nem sobreajuste.",
            "Grade pequena SMA10/20/30 × SMA40/50/60; resultados dependem da amostra e dos custos informados.",
            "Cada janela OOS é simulada com capital inicial próprio; retorno agregado é composto entre folds, não uma carteira contínua com posições carregadas.",
            "OHLC é proxy mid/indicativo; spread é premissa do usuário, não histórico bid-ask.",
            "Não inclui profundidade, impacto de mercado, latência, funding, margem ou execução parcial.",
            "Amostra máxima de 3000 candles ainda é limitada; resultados não demonstram robustez estatística nem desempenho futuro.",
        ],
    }
