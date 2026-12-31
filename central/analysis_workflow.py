"""Deterministic seven-role review of a Binance Spot technical snapshot.

This is a transparent rules-based workflow, not seven autonomous LLMs. It does
not estimate calibrated probabilities, recommend trades, or place orders.
"""
from __future__ import annotations

from math import isfinite
from typing import Any


def build_integrated_report(snapshot: dict[str, Any]) -> dict[str, Any]:
    indicators = snapshot.get("indicators") or {}
    levels = snapshot.get("levels") or {}
    price = float(snapshot["price"])
    sma20 = float(indicators["sma20"])
    sma50 = float(indicators["sma50"])
    rsi = float(indicators["rsi14"])
    volume_ratio = indicators.get("volume_vs_avg20")
    volume_evidence = snapshot.get("volume_evidence") or {}
    technical_evidence = snapshot.get("technical_evidence") or {}
    liquidity = snapshot.get("liquidity") or {}
    liquidity_status = snapshot.get("liquidity_status", "unavailable")
    liquidity_required_fields = ("spread_bps", "best_bid", "best_ask", "bid_depth_quote_1pct", "ask_depth_quote_1pct", "depth_imbalance")
    liquidity_numbers: dict[str, float] = {}
    if isinstance(liquidity, dict):
        for field in liquidity_required_fields:
            try:
                value = float(liquidity.get(field))
            except (TypeError, ValueError, OverflowError):
                continue
            if isfinite(value):
                liquidity_numbers[field] = value
    liquidity_complete = (
        liquidity_status == "available"
        and len(liquidity_numbers) == len(liquidity_required_fields)
        and 0 <= liquidity_numbers.get("spread_bps", -1) <= 1000
        and liquidity_numbers.get("best_bid", 0) > 0
        and liquidity_numbers.get("best_ask", 0) > liquidity_numbers.get("best_bid", 0)
        and liquidity_numbers.get("bid_depth_quote_1pct", 0) > 0
        and liquidity_numbers.get("ask_depth_quote_1pct", 0) > 0
        and -1 <= liquidity_numbers.get("depth_imbalance", 2) <= 1
    )
    technical_sample_size = technical_evidence.get("sample_size")
    try:
        technical_sample_size = int(technical_sample_size)
    except (TypeError, ValueError, OverflowError):
        technical_sample_size = 0
    technical_complete = (
        technical_evidence.get("status") == "validated"
        and technical_sample_size >= 50
        and technical_evidence.get("ohlc_validation") == "passed"
        and technical_evidence.get("chronological_order") == "strictly_increasing"
        and technical_evidence.get("timestamp_validation") == "passed"
    )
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
        volume_note = "volume relativo indisponível ou sem base histórica positiva"
    elif volume_ratio >= 1.5:
        volume_note = f"volume do último candle fechado {volume_ratio:.2f}x a média dos 20 candles anteriores; atividade acima da referência"
    elif volume_ratio <= 0.5:
        volume_note = f"volume do último candle fechado {volume_ratio:.2f}x a média dos 20 candles anteriores; atividade abaixo da referência"
    else:
        volume_note = f"volume do último candle fechado {volume_ratio:.2f}x a média dos 20 candles anteriores; próximo da referência"
    recent_volume_ratio = indicators.get("volume_sma5_vs_avg20")
    if recent_volume_ratio is not None:
        volume_note += f"; média dos últimos 5 candles = {recent_volume_ratio:.2f}x a média anterior de 20"
    taker_buy_ratio = indicators.get("taker_buy_ratio_20")
    taker_buy_quote_ratio = indicators.get("taker_buy_quote_ratio_20")
    if taker_buy_ratio is not None:
        volume_note += f"; taker-buy reportado = {taker_buy_ratio:.1%} do volume-base nos últimos 20 candles"
    if taker_buy_quote_ratio is not None:
        volume_note += f"; taker-buy cotado = {taker_buy_quote_ratio:.1%} do volume em moeda de cotação"
    quote_volume = indicators.get("quote_volume_20_sum")
    trade_count = indicators.get("trade_count_20_sum")
    spot_ticker = snapshot.get("spot_24h_ticker") or {}
    spot_ticker_status = str(spot_ticker.get("status") or "unavailable")
    if spot_ticker_status in {"available", "stale"}:
        try:
            ticker_change = float(spot_ticker.get("price_change_pct"))
            ticker_quote_volume = float(spot_ticker.get("quote_volume"))
            ticker_base_volume = float(spot_ticker.get("volume_base"))
            ticker_trade_count = int(spot_ticker.get("trade_count"))
            ticker_age = spot_ticker.get("age_seconds")
            ticker_price_gap = spot_ticker.get("last_price_vs_closed_candle_pct")
            spot_ticker_evidence = (
                f"Ticker Spot 24h ({spot_ticker_status}): variação {ticker_change:.3f}%; "
                f"volume base {ticker_base_volume:.8g}; quoteVolume {ticker_quote_volume:.8g}; "
                f"negócios {ticker_trade_count}; faixa {spot_ticker.get('low_price', 'n/d')}–"
                f"{spot_ticker.get('high_price', 'n/d')}; idade {ticker_age if ticker_age is not None else 'n/d'} s; "
                f"distância do lastPrice ao último fechamento {ticker_price_gap if ticker_price_gap is not None else 'n/d'}%."
            )
        except (TypeError, ValueError, OverflowError):
            spot_ticker_evidence = "Ticker Spot 24h retornou campos incompletos ou inválidos; não utilizado."
    else:
        spot_ticker_evidence = "Ticker Spot 24h indisponível; não foi inferida variação nem volume de 24h."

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
            "status": "concluído" if technical_complete else "dados insuficientes",
            "finding": f"{trend}. {momentum}. Viés descritivo informado pela análise-base: {snapshot.get('bias', 'indisponível')}.",
            "evidence": [
                f"Preço: {price:.8g}; SMA20: {sma20:.8g}; SMA50: {sma50:.8g}; RSI14: {rsi:.2f}.",
                f"Faixa observada nos últimos 20 candles: suporte {support:.8g}; resistência {resistance:.8g}.",
                f"Validação técnica: {technical_evidence.get('status', 'não informada')}; amostra: {technical_evidence.get('sample_size', 'não informada')} candles; OHLC: {technical_evidence.get('ohlc_validation', 'não informado')}; ordem temporal: {technical_evidence.get('chronological_order', 'não informada')}; continuidade: {technical_evidence.get('continuity_status', 'não avaliada')}; lacunas: {technical_evidence.get('gap_count', 'não informado')}.",
                *(technical_evidence.get("limitations", []) if technical_evidence else ["Metadados de validação técnica não fornecidos."]),
            ],
        },
        {
            "agent": "Volume e Liquidez",
            "status": (
                "concluído" if volume_evidence.get("status") == "available" and liquidity_complete
                else "parcial" if volume_evidence.get("status") == "available" or liquidity_status in {"partial", "available_with_reference_gap", "available_consistency_unverified"}
                else "dados insuficientes"
            ),
            "finding": (
                volume_note + ". " +
                (
                    f"Spread observado: {float(liquidity['spread_bps']):.4f} pontos-base; "
                    f"{liquidity.get('depth_side_bias', 'desequilíbrio não informado')} no livro. "
                    "A leitura é momentânea e não confirma fluxo executado."
                    if liquidity and liquidity.get("spread_bps") is not None else "Livro de ofertas, spread e profundidade indisponíveis."
                )
            ),
            "evidence": [
                f"Qualidade do volume: {volume_evidence.get('status', 'não informada')}; tipo: {snapshot.get('volume_source', volume_evidence.get('volume_type', 'origem não especificada'))}.",
                spot_ticker_evidence,
                "Volume do último candle comparado à média dos 20 candles anteriores; média dos últimos 5 comparada à mesma referência.",
                *([f"Volume cotado acumulado nos últimos 20 candles: {quote_volume:.8g}."] if quote_volume is not None else ["Volume cotado não disponibilizado pela fonte selecionada."]),
                *([f"Quantidade de negócios reportada nos últimos 20 candles: {trade_count}."] if trade_count is not None else ["Contagem de negócios não disponibilizada pela fonte selecionada."]),
                *([f"Proporção taker-buy em volume-base: {taker_buy_ratio:.4f}; não é inferência de fluxo institucional."] if taker_buy_ratio is not None else ["Fluxo agressor taker-buy não disponibilizado ou não validável pela fonte."]),
                *([f"Proporção taker-buy em volume cotado: {taker_buy_quote_ratio:.4f}."] if taker_buy_quote_ratio is not None else []),
                *(
                    [
                        f"Melhor compra: {liquidity.get('best_bid', 'n/d')}; melhor venda: {liquidity.get('best_ask', 'n/d')}.",
                        f"Profundidade nocional até 0,1%: compra {liquidity.get('bid_depth_quote_0_1pct', 'n/d')}; venda {liquidity.get('ask_depth_quote_0_1pct', 'n/d')}.",
                        f"Profundidade nocional até 0,5%: compra {liquidity.get('bid_depth_quote_0_5pct', 'n/d')}; venda {liquidity.get('ask_depth_quote_0_5pct', 'n/d')}.",
                        f"Profundidade nocional até 1%: compra {liquidity.get('bid_depth_quote_1pct', 'n/d')}; venda {liquidity.get('ask_depth_quote_1pct', 'n/d')}.",
                        f"Desequilíbrio de profundidade: {liquidity.get('depth_imbalance', 'n/d')} (-1 vendedor; +1 comprador).",
                        liquidity.get("spread_calculation", "Fórmula do spread não fornecida pela fonte."),
                        liquidity.get("depth_calculation", "Fórmula de profundidade não fornecida pela fonte."),
                        f"Origem do horário do livro: {liquidity.get('observed_at_source', 'não informada')}; diferença temporal entre fechamento do candle e recebimento local do snapshot.",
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
            "reason": "A revisão é descritiva; a qualidade técnica e de volume é explicitada por fonte, o contexto macro/notícias tem cobertura delimitada e pode conter fontes indisponíveis, e faltam parâmetros individuais de risco. O livro de ofertas é apenas uma fotografia momentânea e não comprova fluxo executado.",
            "order_execution": "disabled",
        },
        "disclaimer": "Ciclo determinístico de sete papéis; não são sete modelos de IA autônomos. Dados públicos Spot, somente leitura. Nenhuma ordem é criada ou enviada.",
    }
