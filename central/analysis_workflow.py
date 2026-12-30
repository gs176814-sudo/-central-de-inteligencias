"""Deterministic seven-role review of a Binance Spot technical snapshot.

This is a transparent rules-based workflow, not seven autonomous LLMs. It does
not estimate calibrated probabilities, recommend trades, or place orders.
"""
from __future__ import annotations

from typing import Any


def build_integrated_report(snapshot: dict[str, Any]) -> dict[str, Any]:
    indicators = snapshot.get("indicators") or {}
    levels = snapshot.get("levels") or {}
    price = float(snapshot["price"])
    sma20 = float(indicators["sma20"])
    sma50 = float(indicators["sma50"])
    rsi = float(indicators["rsi14"])
    volume_ratio = indicators.get("volume_vs_avg20")
    liquidity = snapshot.get("liquidity") or {}
    macro = snapshot.get("macro") or {}
    official_news = snapshot.get("official_news") or {}
    macro_indicators = macro.get("indicators") or {}
    support = float(levels["support_20"])
    resistance = float(levels["resistance_20"])

    if price > sma20 > sma50:
        trend = "alinhamento altista: preço > SMA20 > SMA50"
    elif price < sma20 < sma50:
        trend = "alinhamento baixista: preço < SMA20 < SMA50"
    else:
        trend = "médias/preço sem alinhamento direcional completo"

    if rsi >= 70:
        momentum = "RSI em faixa tradicionalmente sobrecomprada (>=70); risco de extensão"
    elif rsi <= 30:
        momentum = "RSI em faixa tradicionalmente sobrevendida (<=30); isso não confirma reversão"
    else:
        momentum = "RSI entre 30 e 70; sem extremo clássico pelo RSI"

    if volume_ratio is None:
        volume_note = "volume relativo indisponível"
    elif volume_ratio >= 1.5:
        volume_note = f"volume do candle {volume_ratio:.2f}x a média de 20; atividade acima da referência"
    elif volume_ratio <= 0.5:
        volume_note = f"volume do candle {volume_ratio:.2f}x a média de 20; atividade abaixo da referência"
    else:
        volume_note = f"volume do candle {volume_ratio:.2f}x a média de 20; próximo da referência"

    macro_evidence = []
    for key, label in (("selic_meta", "Meta Selic"), ("usd_brl", "Dólar venda"), ("ibc_br", "IBC-Br")):
        item = macro_indicators.get(key) or {}
        if item.get("status") == "available":
            latest = item.get("latest") or {}
            macro_evidence.append(
                f"{label}: {latest.get('value')} {item.get('unit', '')} (referência {latest.get('date')}; frescor {item.get('freshness', 'não informado')}, idade {item.get('data_age_days', 'não informada')} dia(s))."
            )
        else:
            macro_evidence.append(f"{label}: indisponível nesta consulta.")
    macro_available = sum(item.get("status") == "available" for item in macro_indicators.values())
    news_items = official_news.get("items") or []
    news_sources = official_news.get("available_sources", 0)
    calendar = snapshot.get("economic_calendar") or {}
    calendar_events = calendar.get("events") or [] if isinstance(calendar, dict) else []
    calendar_sources = calendar.get("sources") or [] if isinstance(calendar, dict) else []
    calendar_available = any(x.get("status") == "available" for x in calendar_sources if isinstance(x, dict))
    macro_task_complete = bool(macro_available or calendar_available)
    macro_context_available = bool(macro_task_complete or news_sources)
    news_evidence = [
        f"{item.get('source', 'Fonte institucional')}: {item.get('title', 'Título indisponível')} (publicado: {item.get('published_at') or 'data não informada'})."
        for item in news_items[:3] if isinstance(item, dict)
    ]
    calendar_evidence = [
        f"{item.get('source', 'Fonte')}: {item.get('title', 'Evento')} — {item.get('starts_at', 'horário indisponível')} ({item.get('source_timezone', 'fuso não informado')})."
        for item in calendar_events[:3] if isinstance(item, dict)
    ]

    roles = [
        {
            "agent": "Orquestrador",
            "status": "concluído",
            "finding": f"Revisão estruturada de {snapshot['symbol']} na Binance Spot ({snapshot['interval']}); fonte: {snapshot['source']}.",
            "evidence": ["Dados públicos de candles; consulta somente leitura."],
        },
        {
            "agent": "Macro e Notícias",
            "status": "concluído" if macro_task_complete else "parcial" if news_sources else "dados insuficientes",
            "finding": (
                ("Séries oficiais do Banco Central disponíveis. " if macro_available else "Séries do Banco Central indisponíveis. ")
                + ("Publicações primárias do BCB, Fed e BCE consultadas; cobertura institucional delimitada, não imprensa global."
                   if news_sources else "Feeds oficiais do BCB, Fed e BCE indisponíveis nesta consulta.")
                + (" Calendário oficial Copom/FOMC/BLS consultado." if calendar_available else " Calendário macro indisponível nesta consulta.")
                if macro_context_available else
                "Fontes macroeconômicas e feeds oficiais não retornaram dados válidos. Nenhuma conclusão macro deve ser presumida."
            ),
            "evidence": [
                *macro_evidence,
                *news_evidence,
                *calendar_evidence,
                f"Publicações institucionais recentes: {len(news_items)} item(ns) de {news_sources} feed(s) disponíveis (BCB/Fed/BCE).",
                f"Calendário macro: {len(calendar_events)} evento(s) no horizonte; {sum(x.get('status') == 'available' for x in calendar_sources if isinstance(x, dict))} fonte(s) de calendário disponíveis.",
                "Fontes: BCB SGS/Atas do Copom; Federal Reserve; BCE; calendário oficial BLS.",
                *(macro.get("limitations", []) if macro else ["Contexto macro não consultado."]),
                *(calendar.get("limitations", []) if isinstance(calendar, dict) else []),
            ],
        },
        {
            "agent": "Analista Técnico",
            "status": "concluído",
            "finding": f"{trend}. {momentum}. Viés descritivo informado pela análise-base: {snapshot.get('bias', 'indisponível')}.",
            "evidence": [
                f"Preço: {price:.8g}; SMA20: {sma20:.8g}; SMA50: {sma50:.8g}; RSI14: {rsi:.2f}.",
                f"Faixa observada nos últimos 20 candles: suporte {support:.8g}; resistência {resistance:.8g}.",
            ],
        },
        {
            "agent": "Volume e Liquidez",
            "status": "parcial" if liquidity else "dados insuficientes",
            "finding": (
                volume_note + ". " +
                (
                    f"Spread observado: {liquidity['spread_bps']:.4f} pontos-base; "
                    f"{liquidity['depth_side_bias']} no livro. "
                    "A leitura é momentânea e não confirma fluxo executado."
                    if liquidity else "Livro de ofertas, spread e profundidade indisponíveis."
                )
            ),
            "evidence": [
                "Volume do candle comparado à média dos últimos 20 candles.",
                *(
                    [
                        f"Melhor compra: {liquidity['best_bid']:.8g}; melhor venda: {liquidity['best_ask']:.8g}.",
                        f"Profundidade nocional até 1%: compra {liquidity['bid_depth_quote_1pct']:.8g}; venda {liquidity['ask_depth_quote_1pct']:.8g}.",
                        f"Desequilíbrio de profundidade: {liquidity['depth_imbalance']:.4f} (-1 vendedor; +1 comprador).",
                        liquidity.get("spread_calculation", "Fórmula do spread não fornecida pela fonte."),
                        liquidity.get("depth_calculation", "Fórmula de profundidade não fornecida pela fonte."),
                        f"Origem do horário do livro: {liquidity.get('observed_at_source', 'não informada')}; diferença temporal é entre fechamento do candle e recebimento local do snapshot.",
                        *liquidity.get("limitations", []),
                    ] if liquidity else ["Livro de ofertas, spread e profundidade indisponíveis ou inválidos nesta consulta."]
                ),
            ],
        },
        {
            "agent": "Gestão de Risco",
            "status": "concluído",
            "finding": "Sem saldo, tamanho de posição, preço de entrada e tolerância a perda, não há cálculo responsável de exposição ou risco-retorno. Nenhuma operação é proposta.",
            "evidence": [
                f"Níveis técnicos observados: {support:.8g} a {resistance:.8g}. São referências históricas recentes, não stops.",
                "Custos, slippage, volatilidade intraperíodo e perfil do operador não avaliados.",
            ],
        },
        {
            "agent": "Revisor Cético",
            "status": "concluído",
            "finding": "A hipótese direcional pode falhar em lateralização, rompimento falso ou mudança abrupta de contexto. RSI e médias são derivados do preço e podem atrasar.",
            "evidence": [
                "A leitura não inclui fluxo de ordens nem cobertura de imprensa mundial; publicações institucionais selecionadas não confirmam impacto causal por si só.",
                "Máxima/mínima de 20 candles não garantem suporte/resistência futuros.",
            ],
        },
        {
            "agent": "Síntese e Relatórios",
            "status": "concluído",
            "finding": f"Resultado descritivo: viés {snapshot.get('bias', 'indisponível')}; confiança probabilística não calculada. A evidência disponível é incompleta para decisão operacional.",
            "evidence": [
                "Próxima validação necessária: maturidade da amostra de previsões e persistência temporal da profundidade do livro; o contexto macro/notícias é consultado no escopo documentado.",
                "Este relatório não é recomendação de investimento.",
            ],
        },
    ]

    return {
        "workflow": "binance_spot_seven_role_review_v1",
        "mode": "rules_based_read_only",
        "symbol": snapshot["symbol"],
        "market": snapshot["market"],
        "interval": snapshot["interval"],
        "observed_at": snapshot["observed_at"],
        "source": snapshot["source"],
        "snapshot": snapshot,
        "roles": roles,
        "decision": {
            "stance": "sem_sinal_operacional",
            "probability": None,
            "confidence": "não calculada",
            "reason": "A revisão é descritiva; o contexto macro/notícias tem cobertura delimitada e pode conter fontes indisponíveis, e faltam parâmetros individuais de risco. O livro de ofertas é apenas uma fotografia momentânea.",
            "order_execution": "disabled",
        },
        "disclaimer": "Ciclo determinístico de sete papéis; não são sete modelos de IA autônomos. Dados públicos Spot, somente leitura. Nenhuma ordem é criada ou enviada.",
    }
