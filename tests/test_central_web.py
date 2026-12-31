from pathlib import Path
import unittest

class WebMvpTests(unittest.TestCase):
    def setUp(self):
        self.path = Path(__file__).resolve().parents[1] / "central" / "web" / "index.html"
        self.html = self.path.read_text(encoding="utf-8")

    def test_guided_radar_requires_freshness_and_liquidity_gates_and_reports_rejections(self):
        for fragment in (
            "include_liquidity:'true'",
            "gate.status!=='approved'",
            "Ativos excluídos pelos gates de dados",
            "freshness_age_seconds",
            "bid_depth_quote_1pct",
            "ask_depth_quote_1pct",
            "GATES APROVADOS",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.html)

    def test_market_analysis_displays_volume_liquidity_and_technical_evidence(self):
        for fragment in (
            "include_liquidity='true'",
            "Volume negociado e fluxo reportado",
            "volume_sma5_vs_avg20",
            "quote_volume_20_sum",
            "taker_buy_quote_ratio_20",
            "bid_depth_quote_0_1pct",
            "bid_depth_quote_0_5pct",
            "bid_depth_quote_1pct",
            "spread_pct",
            "continuity_status",
            "gap_count",
            "radar_gate",
            "Gates aprovados",
            "Profundidade passiva não equivale a volume executado",
            "volumeSma5:",
            "takerBuy:",
            "bidDepth01:",
            "bidDepth05:",
            "gapCount:",
            "Média 5/20",
            "Profundidade bid/ask 0,1%",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.html)

    def test_dashboard_is_standalone_and_portuguese(self):
        self.assertIn('<html lang="pt-BR">', self.html)
        self.assertIn("<title>Central de Inteligências</title>", self.html)
        self.assertIn("localStorage", self.html)

    def test_market_workspace_groups_panels_by_function_without_changing_routes(self):
        for label in (
            "Mercado", "Derivativos", "Fontes", "Estudo", "Contexto", "Conta Spot",
            "Derivativos e modalidades", "Fontes complementares",
            "Estratégias e validação", "Contexto macroeconômico e notícias",
        ):
            with self.subTest(label=label):
                self.assertIn(label, self.html)
        for panel_id in (
            "spotMarketPanel", "futuresContextPanel", "optionsContextPanel",
            "marginContextPanel", "mt5BridgePanel", "manualCsvPanel",
            "backtestPanel", "economicCalendarPanel", "globalNewsPanel",
            "binanceAccountPanel",
        ):
            with self.subTest(panel_id=panel_id):
                self.assertIn('id="' + panel_id + '"', self.html)
                self.assertIn('href="#' + panel_id + '"', self.html)
        self.assertIn("não representa cobertura mundial de imprensa", self.html)

    def test_mobile_navigation_preserves_group_labels_and_touch_targets(self):
        self.assertIn("position:sticky;top:0;z-index:4", self.html)
        self.assertIn("scroll-snap-type:x proximity", self.html)
        self.assertIn("overscroll-behavior-x:contain", self.html)
        self.assertIn(".nav-group-label{display:block", self.html)
        self.assertIn(".nav-group{display:flex;flex:0 0 auto", self.html)
        self.assertIn("min-height:42px", self.html)
        self.assertIn("min-height:40px", self.html)
        for label in (
            "Visão geral", "Mercado", "Plataformas", "Operações",
            "Equipe de IA", "Memória", "Configurações",
        ):
            with self.subTest(label=label):
                self.assertIn('class="nav-group-label">' + label + '</span>', self.html)

    def test_overview_embeds_manager_chat_and_keeps_guided_workflow_separate(self):
        overview_start = self.html.index('<section id="overview"')
        overview_end = self.html.index("</section>", overview_start)
        manager_start = self.html.index('<section id="manager"')
        manager_end = self.html.index("</section>", manager_start)
        chat = self.html.index('id="managerChatPanel"')
        guided = self.html.index('id="guidedWorkflow"')

        self.assertLess(overview_start, chat)
        self.assertLess(chat, overview_end)
        self.assertNotIn('id="managerChatPanel"', self.html[manager_start:manager_end])
        self.assertLess(manager_start, guided)
        self.assertLess(guided, manager_end)
        self.assertEqual(self.html.count('id="managerChatPanel"'), 1)
        self.assertEqual(self.html.count('id="managerChatForm"'), 1)
        self.assertIn("overview-manager-chat", self.html)

    def test_multi_agent_market_review_persists_forecast(self):
        server_path = Path(__file__).resolve().parents[1] / "central" / "server.py"
        server = server_path.read_text(encoding="utf-8")
        self.assertIn('@app.post("/api/market/agents")', server)
        self.assertIn("stored = configured_store().create_market_forecast(forecast)", server)
        self.assertIn("const source=document.getElementById('marketSource')?.value||'binance_spot'", self.html)
        self.assertIn("const params=new URLSearchParams({symbol,interval,source})", self.html)
        self.assertIn("api('/api/market/agents?'+params.toString(),{method:'POST'})", self.html)
        self.assertNotIn("api('/api/market/agents?symbol='+encodeURIComponent(symbol)+'&interval='+encodeURIComponent(interval),{method:'POST'})", self.html)
        self.assertNotIn("api('/api/market/agents?symbol='+encodeURIComponent(symbol)+'&interval='+encodeURIComponent(interval),{method:'GET'})", self.html)
        self.assertIn("d.forecast_record", self.html)

    def test_external_execution_is_explicitly_disabled(self):
        self.assertIn("Nenhuma ordem ou operação é enviada", self.html)
        self.assertIn("não autentica o CEO", self.html)
        self.assertIn("três etapas de IA", self.html)
        self.assertIn("provedores configurados no servidor", self.html)
        self.assertIn("Testar conexão dos provedores", self.html)
        self.assertIn("/api/agents/ai-status/check", self.html)

    def test_core_workflows_are_present(self):
        for marker in ("taskForm", "agentForm", "approvalForm", "memoryForm", "projectForm", "exportData"):
            with self.subTest(marker=marker):
                self.assertIn(marker, self.html)

    def test_cancel_keeps_local_data_but_keeps_backend_authenticated(self):
        self.assertIn("let syncPaused=localStorage.getItem(KEY+'.sync-paused')==='true'", self.html)
        self.assertIn("function preserveLocalSession(token,revision)", self.html)
        self.assertIn("localStorage.setItem(KEY+'.sync-paused','true')", self.html)
        self.assertIn("localStorage.removeItem(KEY+'.sync-paused')", self.html)
        self.assertIn("function restoreSession()", self.html)
        self.assertIn("snapshotsMatch(sharedData(),payload.data)", self.html)
        self.assertIn("apiToken=token;", self.html)
        self.assertIn("syncPaused=true", self.html)
        self.assertIn("if(apiToken&&!syncPaused)", self.html)
        self.assertIn("BACKEND AUTENTICADO • SINCRONIZAÇÃO PAUSADA", self.html)

    def test_expired_session_is_detected_and_reconnect_is_requested(self):
        self.assertIn("window.centralHandleAuthFailure", self.html)
        self.assertIn("response.status===401", self.html)
        self.assertIn("SESSÃO EXPIRADA • CLIQUE EM CONECTAR BANCO", self.html)
        self.assertIn("central-session-expired", self.html)

    def test_paper_trade_ui_displays_entry_and_exit_spread_provenance(self):
        self.assertIn("Spread entrada:", self.html)
        self.assertIn("Spread saída:", self.html)
        self.assertIn("spread atual do livro Spot", self.html)
        self.assertIn("exit_spread_source", self.html)

    def test_paper_trade_ui_displays_automatic_exit_spread_timing_provenance(self):
        self.assertIn("exit_spread_lag_seconds", self.html)
        self.assertIn("exit_spread_observed_at_source", self.html)
        self.assertIn("Defasagem do snapshot:", self.html)
        self.assertIn("local_receipt_time", self.html)

    def test_connector_status_panel_is_explicit_about_live_and_historical_state(self):
        self.assertIn('id="refreshConnectorStatus"', self.html)
        self.assertIn('id="connectorStatusSummary"', self.html)
        self.assertIn("/api/connectors/status?symbol=BTCUSDT", self.html)
        self.assertIn("Último uso registrado", self.html)
        self.assertIn("Consulta pontual • somente leitura", self.html)
        self.assertIn("Verificação concluída", self.html)
        self.assertIn("Feed observado", self.html)
        self.assertIn("freshness_age_seconds", self.html)

    def test_forecast_evaluation_uses_backend_persistent_cursor(self):
        self.assertNotIn("forecastEvaluationOffset", self.html)
        self.assertIn("/api/market/forecasts/evaluate?limit=3", self.html)

    def test_forecast_history_shows_sample_gated_performance_summary(self):
        self.assertIn('id="forecastPerformanceSummary"', self.html)
        self.assertIn("/api/market/forecasts?limit=50&offset=0", self.html)
        self.assertIn('id="loadMoreForecastHistory"', self.html)
        self.assertIn("total_count", self.html)
        self.assertIn("has_more", self.html)
        self.assertIn("Carregar mais 50 registros", self.html)
        self.assertIn("performance_summary", self.html)
        self.assertIn("accuracy_pct", self.html)
        self.assertIn("wilson_95_pct", self.html)
        self.assertIn("min_samples_for_metrics", self.html)
        self.assertIn("perf.invalid_outcomes", self.html)
        self.assertIn("Amostra provisória", self.html)
        self.assertIn("g.sample_status", self.html)

    def test_walk_forward_ui_calls_oos_endpoint_and_shows_folds(self):
        self.assertIn('id="runWalkForward"', self.html)
        self.assertIn("Backtest histórico • Binance / Kraken / OKX Spot • simulação", self.html)
        self.assertIn('<option value="okx_spot">OKX Spot • até 3.000 candles</option>', self.html)
        self.assertIn("/api/market/backtest/walk-forward", self.html)
        self.assertIn("data.out_of_sample_compounded_return_pct", self.html)
        self.assertIn("data.folds_count", self.html)
        self.assertIn("out_of_sample_buy_hold_return_pct", self.html)
        self.assertIn("data.parameter_selection", self.html)
        self.assertIn("test_start_time_ms", self.html)
        self.assertIn("test_end_time_ms", self.html)
        self.assertIn("SMA10/20/30 × SMA40/50/60", self.html)

    def test_walk_forward_ui_displays_evidence_gate_and_robust_selection(self):
        for fragment in (
            "EVIDÊNCIA INSUFICIENTE",
            "EVIDÊNCIA PROVISÓRIA — NÃO VALIDADA",
            "data.evidence_status",
            "data.evidence_reasons",
            "training_validation_mad_net_return_pct",
            "training_validation_robust_score_pct",
            "statistical_validation",
            "spreadEvidence.note",
            "Retorno composto OOS (descritivo)",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.html)

    def test_forecast_performance_displays_structured_source_separately(self):
        self.assertIn("g.market_data_source||'unknown'", self.html)
        self.assertIn("Tipo de fonte", self.html)
        self.assertIn("Rótulo da fonte", self.html)

    def test_backtest_requires_and_passes_explicit_spread(self):
        self.assertIn('id="btSpread"', self.html)
        self.assertIn("spread_bps:Number($('#btSpread').value)", self.html)
        self.assertIn("Informe o spread total em bps", self.html)
        self.assertIn("data.quoted_spread_bps", self.html)

    def test_paper_risk_and_manual_trade_include_quoted_spread(self):
        self.assertIn('id="paperSpread"', self.html)
        self.assertIn("Informe 0 se desconhecido", self.html)
        self.assertIn("Informe o spread total em bps", self.html)
        self.assertIn("spread_bps:n('paperSpread')", self.html)
        self.assertIn("spread_bps:Number($('#paperSpread').value)", self.html)
        self.assertIn("d.quoted_spread_bps", self.html)

    def test_paper_trading_uses_restored_http_only_session_without_token(self):
        start = self.html.index("const panel=document.getElementById('paperTradingPanel')")
        end = self.html.index("</script>", start)
        paper_script = self.html[start:end]
        self.assertIn("credentials:'same-origin'", paper_script)
        self.assertIn("if(token)headers.Authorization='Bearer '+token", paper_script)
        self.assertNotIn("if(!token)throw Error", paper_script)


    def test_docker_entrypoint_forwards_termination_to_uvicorn(self):
        dockerfile = (Path(__file__).resolve().parents[1] / "Dockerfile.central").read_text(encoding="utf-8")
        self.assertIn('exec uvicorn central.server:app', dockerfile)

    def test_agent_status_uses_effective_provider_instead_of_hardcoding_groq(self):
        self.assertIn("function agentProviderLabel()", self.html)
        self.assertIn("c.provider", self.html)
        self.assertIn("(c.providers||[])", self.html)
        self.assertIn("Conexão validada • '+provider", self.html)
        self.assertIn("API compartilhada ('+agentProviderLabel()+')", self.html)
        self.assertNotIn("Groq conectada • API compartilhada", self.html)
        self.assertNotIn("API compartilhada (Groq)", self.html)

    def test_agent_execution_exposes_operational_status_not_internal_findings(self):
        self.assertIn("Detalhes operacionais das três etapas", self.html)
        self.assertIn("provedor não identificado", self.html)
        self.assertIn("Análise primária:", self.html)
        self.assertIn("Auditoria independente:", self.html)
        self.assertIn("Requisições restantes:", self.html)
        self.assertIn("Tokens restantes:", self.html)
        self.assertIn("Síntese estruturada de convergências, divergências e gates", self.html)
        self.assertIn("Convergências:", self.html)
        self.assertIn("Divergências:", self.html)
        self.assertIn("Fatos verificados:", self.html)
        self.assertIn("Especialistas indisponíveis:", self.html)
        self.assertIn("não são expostos", self.html)
        self.assertIn("fallback_from", self.html)
        self.assertIn("fallback_attempt", self.html)
        self.assertIn("fallback_reason", self.html)
        self.assertIn("/api/market/forecasts/evaluate?limit=3", self.html)
        self.assertIn("Resultado por horizonte", self.html)
        self.assertIn("futuresContextPanel", self.html)
        self.assertIn("/api/market/futures?symbol=", self.html)
        self.assertIn("loadFuturesContext", self.html)
        self.assertIn("optionsContextPanel", self.html)
        self.assertIn("/api/market/options?underlying=", self.html)
        self.assertIn("loadOptionsContext", self.html)
        self.assertIn("const fmtOptions=", self.html)
        self.assertIn("fmtOptions(x.best_bid)", self.html)
        self.assertIn("fmtOptions(x.best_ask)", self.html)
        self.assertIn("ticker_24h", self.html)
        self.assertIn("volume_contracts", self.html)
        self.assertIn("amount_quote", self.html)
        self.assertIn("fmtOptions(data.underlying_index_price)", self.html)
        self.assertIn("x.reason||", self.html)
        self.assertIn("marginContextPanel", self.html)
        self.assertIn("/api/market/margin?symbol=", self.html)
        self.assertIn("loadMarginContext", self.html)
        self.assertIn("mt5BridgePanel", self.html)
        self.assertIn("/api/market/mt5/latest?", self.html)
        self.assertIn("loadMt5Status", self.html)

    def test_no_remote_script_or_stylesheet_dependencies(self):
        self.assertNotIn("<script src=", self.html)
        self.assertNotIn('<link rel="stylesheet" href="http', self.html)
    def test_paper_monitor_runs_every_minute_only_when_page_visible(self):
        self.assertIn("/api/paper/trades/monitor", self.html)
        self.assertIn("window.setInterval(monitor,60000)", self.html)
        self.assertIn("document.visibilityState==='hidden'", self.html)
        self.assertIn("document.addEventListener('visibilitychange'", self.html)
        self.assertIn("a cada 60 segundos", self.html)
        self.assertIn("Não é vigilância 24/7", self.html)
        self.assertIn("vela que já estava em formação", self.html)


    def test_appearance_preferences_support_light_dark_and_accent_palettes(self):
        self.assertIn('id="appearanceTheme"', self.html)
        self.assertIn('id="appearanceAccent"', self.html)
        self.assertIn('data-theme="light"', self.html)
        self.assertIn('data-accent="violet"', self.html)
        self.assertIn("central-inteligencias-appearance-v1", self.html)
        self.assertIn("localStorage.setItem(STORAGE_KEY", self.html)
        self.assertIn("applyPreferences(readPreferences(),false)", self.html)

    def test_integration_status_copy_matches_real_capabilities(self):
        self.assertIn("Dados públicos + paper trading", self.html)
        self.assertIn("Ponte local read-only", self.html)
        self.assertIn("CSV manual", self.html)
        self.assertIn("Nenhuma ordem ou operação é enviada", self.html)
        self.assertNotIn("Corretoras ainda não estão conectadas.", self.html)
        self.assertNotIn("Ainda não há login individual, APIs de IA, corretoras ou execução financeira.", self.html)


    def test_personal_binance_credential_form_does_not_persist_secrets_in_browser(self):
        self.assertIn('id="binanceApiKey" type="password" autocomplete="off"', self.html)
        self.assertIn('id="binanceApiSecret" type="password" autocomplete="off"', self.html)
        self.assertIn("saveBinanceCredentials", self.html)
        self.assertIn("$('#binanceApiKey').value='';$('#binanceApiSecret').value='';", self.html)
        script_start = self.html.index("const panel=document.getElementById('binanceAccountPanel')")
        script_end = self.html.index("</script>", script_start)
        broker_script = self.html[script_start:script_end]
        self.assertNotIn("localStorage", broker_script)
        self.assertNotIn("sessionStorage", broker_script)
        self.assertIn("/api/exchange/binance/spot/credentials", broker_script)
        self.assertIn("/api/exchange/binance/spot/test", broker_script)

    def test_broker_catalog_distinguishes_platform_capabilities_and_limits(self):
        self.assertIn('data-page="brokers"', self.html)
        self.assertIn('id="brokers" class="page"', self.html)
        for platform in ("Binance Spot", "OKX Spot", "Binance USD-M Futures", "Binance Options", "Binance Cross Margin", "MetaTrader 5", "IQ Option", "Quotex"):
            with self.subTest(platform=platform):
                self.assertIn(platform, self.html)
        self.assertIn("Dados públicos", self.html)
        self.assertIn("Ponte local read-only", self.html)
        self.assertIn("CSV manual", self.html)
        self.assertIn("data-broker-target=", self.html)
        self.assertIn("broker-catalog-navigation", self.html)
        self.assertIn("Nenhuma ordem real é enviada", self.html)
        self.assertIn("Nenhuma corretora adicional está declarada como integrada.", self.html)


    def test_agent_team_panel_reads_last_persisted_role_status(self):
        self.assertIn('id="agentRuntimePanel"', self.html)
        self.assertIn('id="agentRuntimeSummary"', self.html)
        self.assertIn('id="agentRuntimeCards"', self.html)
        self.assertIn("agent-runtime-history", self.html)
        self.assertIn("/api/market/forecasts?limit=1", self.html)
        self.assertIn("Não é monitoramento em tempo real", self.html)
        self.assertIn("Provedor:", self.html)
        self.assertIn("Provedor IA", self.html)
        self.assertIn("g.provider", self.html)
        self.assertIn("Modelo:", self.html)
        self.assertIn("Latência:", self.html)
        self.assertIn("Fallback de:", self.html)


    def test_agent_runtime_panel_groups_roles_by_real_orchestration_stage(self):
        self.assertIn("agent-runtime-layout", self.html)
        self.assertIn("agent-runtime-group-grid", self.html)
        self.assertIn("role.group||'Grupo não identificado'", self.html)
        self.assertIn("Análise primária", self.html)
        self.assertIn("Auditoria independente", self.html)
        self.assertIn("Síntese executiva", self.html)
        self.assertIn("Nenhum resultado deste grupo consta na última execução.", self.html)
        self.assertIn("roles.length+'/'+roles.length+' resultados registrados", self.html)
        self.assertNotIn("agent-runtime-grid", self.html)

    def test_broker_catalog_selects_correct_manual_csv_venue(self):
        self.assertIn('data-broker-venue="IQ Option"', self.html)
        self.assertIn('data-broker-venue="Quotex"', self.html)
        self.assertIn("venue.value=button.dataset.brokerVenue", self.html)

    def test_guided_analysis_uses_explicit_broker_and_manual_csv_source(self):
        self.assertIn('id="guidedPlatform"', self.html)
        self.assertIn('option value="mt5">MetaTrader 5', self.html)
        self.assertIn('option value="csv">CSV', self.html)
        self.assertIn('id="guidedCsvVenue"', self.html)
        self.assertIn("function marketSourceParams(symbol,interval)", self.html)
        self.assertIn("binance_spot", self.html)
        self.assertIn("params.venue", self.html)
        self.assertIn("post('/api/market/agents?'+marketSourceParams(symbol,interval)", self.html)
        self.assertIn("guidedOpenCsvImporter", self.html)
        self.assertIn("guidedOpenMt5Panel", self.html)
        self.assertIn("Sinal informativo • avaliação manual do CEO", self.html)
        self.assertIn('id="marketSource"', self.html)
        self.assertIn('id="marketVenue"', self.html)
        self.assertIn("Buscando candles e livro da", self.html)
        self.assertNotIn("ponte local em etapa posterior", self.html)
        self.assertNotIn("importação CSV em etapa posterior", self.html)



    def test_accessibility_has_skip_link_focus_styles_and_labeled_controls(self):
        self.assertIn('href="#main-content"', self.html)
        self.assertIn('<main id="main-content" tabindex="-1">', self.html)
        self.assertIn("prefers-reduced-motion:reduce", self.html)
        self.assertIn(":focus-visible", self.html)
        self.assertIn('aria-label="Arquivo JSON para importar dados da Central"', self.html)
        self.assertIn('aria-label="Mensagem para o Gerente-Geral"', self.html)

    def test_responsive_rules_cover_market_cards_and_mobile_navigation(self):
        self.assertIn("@media(max-width:560px)", self.html)
        self.assertIn(".market-grid{grid-template-columns:repeat(2,minmax(0,1fr))}", self.html)
        self.assertIn("scroll-snap-type:x proximity", self.html)
        self.assertIn("min-width:0", self.html)

    def test_kraken_spot_public_context_is_exposed_in_broker_catalog(self):
        for fragment in (
            'id="platform-kraken-spot"',
            'href="#platform-kraken-spot"',
            'id="krakenPair"',
            'value="XBTUSD"',
            'id="loadKrakenContext"',
            'id="krakenContextResult"',
            "/api/market/kraken?pair=",
            "Dados públicos • read-only",
            "Dados Kraken permanecem separados",
            "Execução:",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.html)


    def test_kraken_spot_is_an_explicit_source_for_manual_and_guided_analysis(self):
        for fragment in (
            '<option value="kraken_spot">Kraken Spot • API pública</option>',
            '<option value="kraken">Kraken Spot • dados públicos</option>',
            "platform==='kraken'?'kraken_spot'",
            "Par Kraken Spot",
            "Ex.: XBTUSD",
            "Kraken Spot: radar e análise multiagente com OHLC e livro da própria venue",
            "include_liquidity:'true'",
            "marketSource",
            "Análise concluída",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.html)
        self.assertIn("source == \"kraken_spot\"", (Path(__file__).resolve().parents[1] / "central" / "server.py").read_text(encoding="utf-8"))


    def test_market_analysis_form_uses_selected_source_and_renders_kraken_ohlc_evidence(self):
        for fragment in (
            '<option value="kraken_spot">Kraken Spot • API pública</option>',
            "form.addEventListener('submit'",
            "source==='manual_csv'",
            "include_liquidity:'true'",
            "fetch('/api/market/analysis?'",
            "krakenEvidenceHtml",
            "latest_closed_candle_trade_count",
            "Não fornecido pela API pública",
            "Kraken Spot: radar e análise multiagente com OHLC e livro da própria venue",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.html)


    def test_okx_spot_public_context_and_explicit_analysis_source_are_exposed(self):
        for fragment in (
            'id="platform-okx-spot"',
            'id="okxInstrument"',
            'value="BTC-USDT"',
            'id="loadOkxContext"',
            'id="okxContextResult"',
            "/api/market/okx?inst_id=",
            '<option value="okx_spot">OKX Spot • API pública</option>',
            '<option value="okx">OKX Spot • dados públicos</option>',
            "platform==='okx'?'okx_spot'",
            "OKX Spot: análise multiagente com OHLC e livro da própria venue",
            "okxEvidenceHtml",
            "latest_closed_candle_volume_base",
            "latest_closed_candle_volume_quote",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.html)
        server = (Path(__file__).resolve().parents[1] / "central" / "server.py").read_text(encoding="utf-8")
        self.assertIn('source == "okx_spot"', server)
        self.assertIn('data_source == "OKX Spot"', server)


if __name__ == "__main__":
    unittest.main()
