import json
import os
import unittest
import threading
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from unittest.mock import patch

from central.agent_runtime import (
    AgentRuntimeUnavailable, generate_multi_agent_review, runtime_status, _call_agent,
    MAX_REQUEST_BYTES, MAX_USER_CONTENT_BYTES, _extract_response_text,
    _validated_trade_plan, _duration_seconds, _wait_for_provider_slot, _update_provider_quota,
    _fallback_if_transient, _build_request_payload,
)


class AgentRuntimeTests(unittest.TestCase):
    def test_high_opportunity_grade_is_preserved_without_operational_plan(self):
        result = _validated_trade_plan(
            json.dumps({
                "status": "sem_entrada", "opportunity_grade": "forte",
                "direction": "long", "reason": "Estrutura forte, aguardando gatilho específico da plataforma.",
            }),
            {"symbol": "EURUSD", "interval": "15m"},
        )
        self.assertEqual(result["status"], "sem_entrada")
        self.assertEqual(result["opportunity_grade"], "forte")
        self.assertEqual(result["direction"], "long")

    def test_neutral_opportunity_grade_is_preserved_without_trade_plan(self):
        result = _validated_trade_plan(
            json.dumps({
                "status": "sem_entrada", "opportunity_grade": "neutra",
                "direction": None, "reason": "Estrutura em consolidação, sem direção clara.",
            }),
            {"symbol": "EURUSD", "interval": "15m"},
        )
        self.assertEqual(result["status"], "sem_entrada")
        self.assertEqual(result["opportunity_grade"], "neutra")
        self.assertIn("consolidação", result["reason"])

    def test_reports_unconfigured_without_secret(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(runtime_status()["configured"])
            with self.assertRaises(AgentRuntimeUnavailable):
                generate_multi_agent_review({"symbol":"BTCUSDT"})

    @patch("central.agent_runtime.urlopen")
    def test_single_agent_uses_server_side_key(self, mocked):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self):
                return json.dumps({"choices":[{"message":{"content":"Conclusão: dados insuficientes."}}]}).encode()
        mocked.return_value = Response()
        with patch.dict(os.environ, {"GROQ_API_KEY":"test-secret"}):
            with patch("central.agent_runtime._wait_for_provider_slot"):
                result = _call_agent("Analista Técnico", "Avalie.", {"price":100})
        self.assertEqual(result["status"], "concluído")
        self.assertNotIn("test-secret", json.dumps(result))

    def test_manager_payload_compacts_raw_audit_vectors_but_keeps_gate_results(self):
        checks = [{"name": f"check_{i}", "detail": "x" * 180, "status": "passed"}
                  for i in range(17)]
        snapshot = {
            "symbol": "BTCUSDT", "market": "Binance Spot", "interval": "1h",
            "observed_at": "2026-12-28T19:44:00Z", "price": 48463.52,
            "indicators": {"sma20": 48512.8, "sma50": 49168.2, "rsi14": 42.08,
                           "volume_vs_avg20": 0.5},
            "calculation_audit": {
                "candle_count": 100, "method": "Wilder",
                "sma20_close_values": [float(i) for i in range(20)],
                "sma50_close_values": [float(i) for i in range(50)],
                "rsi14_changes": [float(i) for i in range(99)],
                "volume_20_values": [float(i) for i in range(20)],
            },
            "independent_validation": {
                "status": "passed", "checks_passed": 17, "checks_failed": 0,
                "checks_inconclusive": 0, "checks": checks,
            },
            "reviewer_gate": {"status": "clear"},
            "synthesis_gate": {"status": "clear"},
            "macro": {"indicators": {"selic_meta": {
                "name": "Meta Selic", "unit": "% a.a.", "status": "available",
                "freshness": "stale", "data_age_days": 8, "freshness_limit_days": 7,
                "latest": {"date": "20/12/2026", "value": 15.0},
            }}},
            "official_news": {"available_sources": 5, "observed_at": "2026-12-29T18:00:00Z", "items": [
                {"source": "Fed", "title": "N" * 500, "summary": "S" * 500}
                for _ in range(4)
            ]},
            "economic_calendar": {
                "generated_at": "2026-12-29T18:00:00Z",
                "timezone_display": "America/Sao_Paulo",
                "sources": [{"name": "BLS", "status": "available", "url": "https://www.bls.gov/schedule/news_release/"}],
                "events": [{"source": "BLS", "title": "Consumer Price Index", "starts_at": "2027-01-13T13:30:00+00:00",
                            "source_timezone": "America/New_York", "impact": "high",
                            "impact_basis": "heurística", "url": "https://www.bls.gov/test", "note": "horário previsto"}],
            },
        }
        prior = [{"agent": f"Especialista {i}", "status": "concluído",
                  "finding": "Conclusão fundamentada. " * 60} for i in range(6)]
        payload = _build_request_payload(
            "openai/gpt-oss-20b", "Gerente-Geral • Orquestrador",
            "Consolide os seis pareceres.", snapshot, prior, "Instruções do gerente."
        )
        self.assertLessEqual(len(payload), MAX_REQUEST_BYTES)
        body = json.loads(payload)
        user = json.loads(body["messages"][1]["content"])
        compact = user["snapshot_publico"]
        self.assertEqual(compact["independent_validation"]["status"], "passed")
        self.assertEqual(compact["reviewer_gate"]["status"], "clear")
        self.assertEqual(compact["synthesis_gate"]["status"], "clear")
        self.assertNotIn("sma50_close_values", compact["calculation_audit"])
        self.assertNotIn("checks", compact["independent_validation"])
        self.assertEqual(compact["macro"]["selic_meta"]["freshness"], "stale")
        self.assertEqual(compact["macro"]["selic_meta"]["data_age_days"], 8)
        self.assertEqual(compact["economic_calendar"]["events"][0]["title"], "Consumer Price Index")
        self.assertEqual(compact["economic_calendar"]["sources"][0]["status"], "available")
        self.assertEqual(len(user["revisoes_anteriores"]), 6)

    @patch("central.agent_runtime.urlopen")
    def test_large_snapshot_is_compacted_below_request_limit(self, mocked):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self):
                return json.dumps({"choices":[{"message":{"content":"Dados insuficientes."}}]}).encode()
        mocked.return_value = Response()
        huge_snapshot = {
            "symbol": "BTCUSDT", "market": "Binance Spot", "interval": "1h",
            "price": 49282.2, "volume": 1234, "bias": "neutro",
            "indicators": {"sma20": 49729, "sma50": 49510, "rsi14": 41.69,
                           "volume_vs_avg20": 2.28, "raw": "X" * 100000},
            "levels": {"support_20": 48915, "resistance_20": 50419},
            "macro": {"indicators": {"selic": {"name": "Selic", "status": "available",
                       "latest": {"date": "27/12/2026", "value": 15.0},
                       "observations": [{"value": 1, "raw": "Y" * 100000}]}}},
            "official_news": {"items": [
                {"source": "Fed", "title": "T" * 10000, "summary": "S" * 10000,
                 "url": "https://example.com/" + "u" * 10000}
                for _ in range(20)
            ]},
            "limitations": ["L" * 10000 for _ in range(20)],
        }
        with patch.dict(os.environ, {"GROQ_API_KEY":"test-secret"}):
            with patch("central.agent_runtime._wait_for_provider_slot"):
                result = _call_agent("Analista Técnico", "Avalie.", huge_snapshot,
                                     [{"agent":"A", "finding":"F" * 10000}] * 7)
        self.assertEqual(result["status"], "concluído")
        request = mocked.call_args.args[0]
        self.assertLessEqual(len(request.data), MAX_REQUEST_BYTES)
        body = json.loads(request.data)
        self.assertEqual(body["max_completion_tokens"], 900)
        self.assertEqual(body["reasoning_effort"], "low")
        self.assertFalse(body["include_reasoning"])
        self.assertNotIn("max_tokens", body)
        user = json.loads(body["messages"][1]["content"])
        self.assertLessEqual(len(body["messages"][1]["content"].encode("utf-8")),
                             MAX_USER_CONTENT_BYTES)
        self.assertNotIn("observations", json.dumps(user))
        self.assertLessEqual(len(user["snapshot_publico"]["official_news"]["items"]), 4)

    @patch("central.agent_runtime.call_compatible")
    def test_transient_primary_failure_uses_openrouter_free(self, mocked):
        mocked.side_effect = [
            {"agent": "Macro e Notícias", "status": "indisponível",
             "finding": "Limite atingido.", "retryable": True},
            {"agent": "Macro e Notícias", "status": "concluído",
             "provider": "OpenRouter", "model": "openrouter/free",
             "finding": "Análise concluída."},
        ]
        with patch.dict(os.environ, {
            "GEMINI_API_KEY": "gemini-test",
            "OPENROUTER_API_KEY": "openrouter-test",
        }, clear=True):
            result = _call_agent("Macro e Notícias", "Analise.", {"symbol": "BTCUSDT"})
        self.assertEqual(result["status"], "concluído")
        self.assertEqual(result["model"], "openrouter/free")
        self.assertEqual(result["fallback_from"], "Google Gemini")
        self.assertEqual(mocked.call_args.args[0], "openrouter")
        self.assertEqual(mocked.call_args.args[3], "openrouter/free")
        self.assertNotIn("openrouter-test", json.dumps(result))

    @patch("central.agent_runtime.call_compatible")
    def test_deprecated_model_404_uses_openrouter_free_fallback(self, mocked):
        mocked.side_effect = [
            {"agent": "Macro e Notícias", "status": "indisponível",
             "provider": "Google Gemini", "model": "gemini-2.5-flash",
             "finding": "O provedor retornou HTTP 404.", "fallback_eligible": True},
            {"agent": "Macro e Notícias", "status": "concluído",
             "provider": "OpenRouter", "model": "openrouter/free",
             "finding": "Análise concluída."},
        ]
        with patch.dict(os.environ, {
            "GEMINI_API_KEY": "gemini-test",
            "OPENROUTER_API_KEY": "openrouter-test",
        }, clear=True):
            result = _call_agent("Macro e Notícias", "Analise.", {"symbol": "BTCUSDT"})
        self.assertEqual(result["status"], "concluído")
        self.assertEqual(result["fallback_from"], "Google Gemini")
        self.assertEqual(result["model"], "openrouter/free")
        self.assertNotIn("openrouter-test", json.dumps(result))

    @patch("central.agent_runtime.call_compatible")
    def test_non_transient_primary_failure_does_not_use_openrouter(self, mocked):
        mocked.return_value = {
            "agent": "Macro e Notícias", "status": "indisponível",
            "finding": "Credencial recusada.", "retryable": False,
        }
        with patch.dict(os.environ, {
            "GEMINI_API_KEY": "gemini-test",
            "OPENROUTER_API_KEY": "openrouter-test",
        }, clear=True):
            result = _call_agent("Macro e Notícias", "Analise.", {"symbol": "BTCUSDT"})
        self.assertEqual(result["status"], "indisponível")
        mocked.assert_called_once()
        self.assertNotIn("retryable", result)

    @patch("central.agent_runtime.urlopen")
    def test_http_413_has_specific_provider_message(self, mocked):
        mocked.side_effect = HTTPError("https://api.groq.com", 413, "Payload Too Large", {}, None)
        with patch.dict(os.environ, {"GROQ_API_KEY":"test-secret"}):
            with patch("central.agent_runtime._wait_for_provider_slot"):
                result = _call_agent("Analista Técnico", "Avalie.", {"price":100})
        self.assertEqual(result["status"], "indisponível")
        self.assertIn("HTTP 413", result["finding"])
        self.assertNotIn("test-secret", result["finding"])

    @patch("central.agent_runtime._call_agent")
    def test_provider_connection_check_verifies_live_call(self, mocked):
        from central.agent_runtime import check_provider_connection
        mocked.return_value = {"status":"concluído","finding":"CONEXÃO OK."}
        with patch("central.agent_runtime.runtime_status", return_value={
            "configured":True,"provider":"Groq","model":"test-model"
        }):
            result = check_provider_connection()
        self.assertTrue(result["connected"])
        self.assertEqual(result["status"],"connected")
        self.assertEqual(result["order_execution"],"disabled")
        self.assertNotIn("api_key", result)
        mocked.assert_called_once()

    def test_provider_connection_check_reports_missing_key(self):
        from central.agent_runtime import check_provider_connection
        with patch("central.agent_runtime.runtime_status", return_value={
            "configured":False,"provider":"Groq","model":"test-model"
        }):
            result = check_provider_connection()
        self.assertFalse(result["connected"])
        self.assertEqual(result["status"], "not_configured")


    @patch("central.agent_runtime.time.monotonic", return_value=100.0)
    def test_provider_quota_headers_update_token_budget(self, _clock):
        import central.agent_runtime as runtime
        headers = {
            "x-ratelimit-remaining-tokens": "4200",
            "x-ratelimit-reset-tokens": "7.66s",
            "x-ratelimit-remaining-requests": "2",
            "x-ratelimit-reset-requests": "2m",
        }
        with patch.object(runtime, "_PROVIDER_TOKENS_REMAINING", None):
            with patch.object(runtime, "_PROVIDER_TOKENS_RESET_AT", None):
                with patch.object(runtime, "_PROVIDER_REQUESTS_REMAINING", None):
                    with patch.object(runtime, "_PROVIDER_REQUESTS_RESET_AT", None):
                        _update_provider_quota(headers)
                        self.assertEqual(runtime._PROVIDER_TOKENS_REMAINING, 4200.0)
                        self.assertAlmostEqual(runtime._PROVIDER_TOKENS_RESET_AT, 107.66)
                        self.assertEqual(runtime._PROVIDER_REQUESTS_REMAINING, 2)
                        self.assertAlmostEqual(runtime._PROVIDER_REQUESTS_RESET_AT, 220.0)

    @patch("central.agent_runtime.time.sleep")
    @patch("central.agent_runtime._call_agent")
    def test_generates_three_stage_pipeline_and_manager_gate(self, mocked, _sleep):
        now = datetime.now(timezone.utc)
        snapshot = {
            "symbol": "BTCUSDT", "market": "Binance Spot", "interval": "1h",
            "price": 100.0, "observed_at": now.isoformat(),
            "last_candle_close_time": (now - timedelta(seconds=30)).isoformat(),
            "calculation_audit": {"method": "Wilder", "sma20_close_values": [100.0] * 20},
            "indicators": {"sma20": 100.0, "sma50": 99.0, "rsi14": 52.0},
            "levels": {"support_20": 95.0, "resistance_20": 105.0},
            "chart_candles": [{"close": 100.0}] * 24,
            "liquidity": {"spread_bps": 2.0, "bid_depth_quote_1pct": 1000},
        }
        reviewer_json = json.dumps({
            "status": "clear", "issues": [], "verified_facts": ["Preço e timeframe conferidos."],
            "risk_notes": ["Sem tamanho de posição informado."],
        })
        manager_json = json.dumps({
            "status": "sem_entrada", "direction": None, "entry": None,
            "stop_loss": None, "take_profit": None, "reason": "Sem vantagem demonstrada.",
            "invalidation": None, "validation_status": "passed",
            "reviewer_gate": "clear", "synthesis_gate": "clear",
        })
        def answer(role, task, context, prior=None):
            if role == "Analista de Mercado":
                return {"agent": role, "status": "concluído", "model": "test", "finding": "Análise primária com evidências."}
            if role == "Revisor Cético e de Risco":
                self.assertEqual(context["symbol"], "BTCUSDT")
                self.assertEqual(prior[0]["agent"], "Analista de Mercado")
                self.assertIn("snapshot original", task)
                return {"agent": role, "status": "concluído", "model": "test", "finding": reviewer_json}
            self.assertEqual(role, "Gerente-Geral • Orquestrador")
            self.assertEqual([item["agent"] for item in prior], ["Analista de Mercado", "Revisor Cético e de Risco"])
            return {"agent": role, "status": "concluído", "model": "test", "finding": manager_json}
        mocked.side_effect = answer
        with patch("central.agent_runtime.runtime_status", return_value={"configured": True, "model": "test"}):
            with patch("central.agent_runtime.validate_market_snapshot", return_value={"status": "passed", "checks": []}):
                result = generate_multi_agent_review(snapshot)
        self.assertEqual(result["total"], 3)
        self.assertEqual(result["completed"], 3)
        self.assertEqual([item["agent"] for item in result["roles"]], [
            "Analista de Mercado", "Revisor Cético e de Risco", "Gerente-Geral • Orquestrador"
        ])
        self.assertEqual([len(group["agents"]) for group in result["groups"]], [1, 1, 1])
        self.assertEqual(mocked.call_count, 3)
        self.assertEqual(result["reviewer_gate"]["status"], "clear")
        self.assertEqual(result["synthesis_gate"]["status"], "clear")
        self.assertEqual(result["trade_plan"]["status"], "sem_entrada")
        self.assertEqual(result["decision"]["order_execution"], "disabled")
        self.assertEqual(result["performance"]["max_concurrency"], 1)
        self.assertEqual(result["workflow"], "central_three_stage_market_review_v3")

    @patch("central.agent_runtime._call_agent")
    def test_pipeline_stops_after_primary_failure_and_marks_inconclusive(self, mocked):
        mocked.return_value = {
            "agent": "Analista de Mercado", "status": "indisponível",
            "model": "test", "finding": "Provedor indisponível.",
        }
        with patch("central.agent_runtime.runtime_status", return_value={"configured": True, "model": "test"}):
            result = generate_multi_agent_review({"symbol": "BTCUSDT"})
        self.assertEqual(mocked.call_count, 1)
        self.assertEqual(result["completed"], 0)
        self.assertEqual(result["total"], 3)
        self.assertEqual(result["trade_plan"]["status"], "sem_entrada")
        self.assertIn("inconclusiva", result["trade_plan"]["reason"])
        self.assertEqual(result["reviewer_gate"]["status"], "blocked")
        self.assertEqual(result["decision"]["order_execution"], "disabled")

    def test_payload_budget_includes_system_prompt_and_progressively_compacts(self):
        snapshot = {
            "symbol": "ETHUSDT", "market": "Binance Spot", "interval": "15m",
            "price": 2500.0, "observed_at": "2026-12-31T12:00:00Z",
            "last_candle_close_time": "2026-12-31T11:45:00Z",
            "chart_candles": [{"close": 2500.0, "volume": 100.0, "padding": "x" * 500} for _ in range(40)],
            "calculation_audit": {"sma20_close_values": [float(x) for x in range(100)], "sma50_close_values": [float(x) for x in range(50)], "rsi14_close_values": [float(x) for x in range(60)], "levels_20_high_values": [float(x) for x in range(20)], "levels_20_low_values": [float(x) for x in range(20)], "volume_20_values": [float(x) for x in range(20)]},
            "official_news": {"items": [{"title": "n" * 1000, "summary": "s" * 1000} for _ in range(8)]},
        }
        system = "Instrução extensa e específica. " * 300
        payload = _build_request_payload(
            "openai/gpt-oss-20b", "Revisor Cético e de Risco",
            "Audite snapshot original e análise anterior.",
            snapshot, [{"agent": "Analista de Mercado", "finding": "f" * 5000}], system,
        )
        body = json.loads(payload)
        self.assertLessEqual(len(payload), MAX_REQUEST_BYTES)
        self.assertLessEqual(len(body["messages"][1]["content"].encode("utf-8")), MAX_USER_CONTENT_BYTES)
        self.assertEqual(body["messages"][0]["content"], system)
        user = json.loads(body["messages"][1]["content"])
        compact = user["snapshot_publico"]
        self.assertEqual(compact["symbol"], "ETHUSDT")
        self.assertEqual(compact["price"], 2500.0)
        self.assertTrue(compact["chart_candles"])
        self.assertIn("sma20_close_values", compact["calculation_audit"])
        self.assertEqual(len(compact["calculation_audit"]["sma20_close_values"]), 20)
        self.assertEqual(len(compact["calculation_audit"]["sma50_close_values"]), 50)
        self.assertEqual(len(compact["calculation_audit"]["rsi14_close_values"]), 51)
        self.assertEqual(len(compact["calculation_audit"]["levels_20_high_values"]), 20)
        self.assertEqual(len(compact["calculation_audit"]["levels_20_low_values"]), 20)
        self.assertEqual(len(compact["calculation_audit"]["volume_20_values"]), 20)


    def test_extracts_text_from_openai_compatible_content_parts(self):
        self.assertEqual(
            _extract_response_text({"choices":[{"message":{"content":[
                {"type":"text","text":"Parte A"},{"type":"text","text":"Parte B"}
            ]}}]}),
            "Parte A\nParte B",
        )

    def test_rejects_malformed_provider_response_with_specific_reason(self):
        with self.assertRaisesRegex(ValueError, "choices válidas"):
            _extract_response_text({"error":{"message":"bad response"}})

    @patch("central.agent_runtime.urlopen")
    def test_audit_inputs_are_forwarded_to_agent_context(self, mocked):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self):
                return json.dumps({"choices":[{"message":{"content":"Auditoria recebida."}}]}).encode()
        mocked.return_value = Response()
        snapshot = {
            "symbol":"BTCUSDT", "price":100,
            "calculation_audit":{
                "candle_count":100,
                "sma20_close_values":[float(x) for x in range(20)],
                "sma50_close_values":[float(x) for x in range(50)],
                "rsi14_close_values":[float(x) for x in range(15)],
                "levels_20_high_values":[float(x) for x in range(20)],
                "levels_20_low_values":[float(x) for x in range(20)],
                "volume_20_values":[float(x) for x in range(20)],
                "method":"explicit calculation method",
            },
        }
        with patch.dict(os.environ, {"GROQ_API_KEY":"test-secret"}):
            with patch("central.agent_runtime._wait_for_provider_slot"):
                result = _call_agent("Analista Técnico", "Audite.", snapshot)
        self.assertEqual(result["status"], "concluído")
        payload = json.loads(mocked.call_args.args[0].data)
        user = json.loads(payload["messages"][1]["content"])
        audit = user["snapshot_publico"]["calculation_audit"]
        self.assertEqual(len(audit["sma50_close_values"]), 50)
        self.assertEqual(audit["method"], "explicit calculation method")


    def _fresh_snapshot(self, now=None):
        now = now or datetime.now(timezone.utc)
        return {
            "symbol": "BTCUSDT", "interval": "1h", "price": 100.0,
            "observed_at": now.isoformat(),
            "last_candle_close_time": (now - timedelta(seconds=30)).isoformat(),
        }


    def test_groq_token_reset_duration_formats_are_parsed(self):
        self.assertAlmostEqual(_duration_seconds("7.66s"), 7.66)
        self.assertAlmostEqual(_duration_seconds("2m59.56s"), 179.56)
        self.assertAlmostEqual(_duration_seconds("350ms"), 0.35)
        self.assertAlmostEqual(_duration_seconds("1d"), 86400.0)
        self.assertIsNone(_duration_seconds("unknown"))

    @patch("central.agent_runtime.time.monotonic", return_value=100.0)
    def test_daily_request_budget_blocks_when_rpd_is_exhausted(self, _clock):
        import central.agent_runtime as runtime
        with patch.object(runtime, "_LAST_PROVIDER_REQUEST_AT", 100.0):
            with patch.object(runtime, "_PROVIDER_REQUESTS_REMAINING", 0):
                with patch.object(runtime, "_PROVIDER_REQUESTS_RESET_AT", 200.0):
                    self.assertFalse(_wait_for_provider_slot(500))

    @patch("central.agent_runtime.time.sleep")
    @patch("central.agent_runtime.time.monotonic", side_effect=[100.0, 108.0, 108.0])
    def test_provider_pacer_waits_for_token_window_reset(self, _clock, sleep_mock):
        import central.agent_runtime as runtime
        with patch.object(runtime, "_LAST_PROVIDER_REQUEST_AT", 100.0):
            with patch.object(runtime, "_PROVIDER_TOKENS_REMAINING", 500.0):
                with patch.object(runtime, "_PROVIDER_TOKENS_RESET_AT", 108.0):
                    _wait_for_provider_slot(1000)
        sleep_mock.assert_called_once_with(8.0)

    def test_primary_auth_or_payment_failure_uses_openrouter_free_fallback(self):
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "test-openrouter"}):
            for code in (401, 402, 403, 404):
                with self.subTest(http_status=code):
                    with patch("central.agent_runtime.call_compatible", return_value={
                        "agent": "Gestão de Risco", "status": "concluído",
                        "provider": "OpenRouter (fallback)", "model": "openrouter/free",
                        "finding": "sem_entrada",
                    }) as fallback:
                        result = _fallback_if_transient({
                            "agent": "Gestão de Risco", "status": "indisponível",
                            "finding": f"HTTP {code}", "retryable": False, "fallback_eligible": True,
                        }, b"{}", "Gestão de Risco", "sambanova", "Meta-Llama-3.3-70B-Instruct")
                    self.assertEqual(result["status"], "concluído")
                    self.assertEqual(result["provider"], "OpenRouter (fallback)")
                    fallback.assert_called_once()

    @patch("central.ai_providers.urlopen")
    def test_sambanova_payment_required_is_openrouter_fallback_eligible(self, mocked):
        from central.ai_providers import call_compatible
        mocked.side_effect = HTTPError("https://api.sambanova.ai/v1/chat/completions", 402, "Payment Required", {}, None)
        with patch.dict(os.environ, {"SAMBANOVA_API_KEY": "test-sambanova"}):
            result = call_compatible("sambanova", json.dumps({"messages": [{"role": "user", "content": "OK"}]}).encode(), "Gestão de Risco", "Meta-Llama-3.3-70B-Instruct")
        self.assertEqual(result["status"], "indisponível")
        self.assertTrue(result["fallback_eligible"])

    def test_gemini_default_uses_current_flash_lite_model(self):
        from central.ai_providers import PROVIDERS
        self.assertEqual(PROVIDERS["gemini"]["default_model"], "gemini-3.5-flash-lite")

    def test_trade_plan_requires_independent_validation_and_all_review_gates(self):
        snapshot = self._fresh_snapshot()
        proposal = json.dumps({
            "status": "proposta", "direction": "long", "entry": 101,
            "stop_loss": 98, "take_profit": 107, "validation_status": "passed",
            "reviewer_gate": "clear", "synthesis_gate": "clear",
        })
        validation = {"status": "passed"}
        reviewer = {"status": "clear"}
        synthesis = {"status": "clear"}
        accepted = _validated_trade_plan(proposal, snapshot, validation, reviewer, synthesis)
        self.assertEqual(accepted["status"], "proposta")
        accepted_with_gaps = _validated_trade_plan(
            proposal, snapshot, {"status": "passed_with_gaps"}, reviewer, synthesis
        )
        self.assertEqual(accepted_with_gaps["status"], "proposta")
        blocked = _validated_trade_plan(proposal, snapshot, {"status": "failed"}, reviewer, synthesis)
        self.assertEqual(blocked["status"], "sem_entrada")
        blocked = _validated_trade_plan(proposal, snapshot, validation, {"status": "blocked"}, synthesis)
        self.assertEqual(blocked["status"], "sem_entrada")
        blocked = _validated_trade_plan(proposal, snapshot, validation, reviewer, {"status": "blocked"})
        self.assertEqual(blocked["status"], "sem_entrada")

    def test_trade_plan_accepts_valid_long_and_short_with_fresh_data(self):
        snapshot = self._fresh_snapshot()
        long_plan = _validated_trade_plan(json.dumps({
            "status": "proposta", "direction": "long",
            "entry": 101, "stop_loss": 98, "take_profit": 107,
            "reason": "Estrutura validada", "invalidation": "Perda do suporte",
        }), snapshot)
        self.assertEqual(long_plan["status"], "proposta")
        self.assertEqual(long_plan["risk_reward"], 2.0)
        self.assertEqual(long_plan["reference_price"], 100.0)
        short_plan = _validated_trade_plan(json.dumps({
            "status": "proposta", "direction": "short",
            "entry": 99, "stop_loss": 102, "take_profit": 93,
            "reason": "Estrutura validada", "invalidation": "Retomada da resistência",
        }), snapshot)
        self.assertEqual(short_plan["status"], "proposta")
        self.assertEqual(short_plan["risk_reward"], 2.0)

    def test_trade_plan_rejects_stale_local_observation(self):
        now = datetime.now(timezone.utc)
        snapshot = self._fresh_snapshot(now)
        snapshot["observed_at"] = (now - timedelta(minutes=6)).isoformat()
        result = _validated_trade_plan(json.dumps({
            "status": "proposta", "direction": "long",
            "entry": 101, "stop_loss": 98, "take_profit": 107,
        }), snapshot)
        self.assertEqual(result["status"], "sem_entrada")
        self.assertIn("5 minutos", result["reason"])

    def test_trade_plan_rejects_stale_candle_and_missing_timestamps(self):
        now = datetime.now(timezone.utc)
        stale = self._fresh_snapshot(now)
        stale["last_candle_close_time"] = (now - timedelta(hours=2)).isoformat()
        plan = json.dumps({
            "status": "proposta", "direction": "long",
            "entry": 101, "stop_loss": 98, "take_profit": 107,
        })
        self.assertEqual(_validated_trade_plan(plan, stale)["status"], "sem_entrada")
        missing = {"price": 100, "interval": "1h"}
        self.assertEqual(_validated_trade_plan(plan, missing)["status"], "sem_entrada")

    def test_trade_plan_rejects_invalid_geometry_and_low_reward_ratio(self):
        snapshot = self._fresh_snapshot()
        invalid_geometry = _validated_trade_plan(json.dumps({
            "status": "proposta", "direction": "long",
            "entry": 101, "stop_loss": 102, "take_profit": 107,
        }), snapshot)
        self.assertEqual(invalid_geometry["status"], "sem_entrada")
        low_rr = _validated_trade_plan(json.dumps({
            "status": "proposta", "direction": "long",
            "entry": 101, "stop_loss": 99, "take_profit": 103,
        }), snapshot)
        self.assertEqual(low_rr["status"], "sem_entrada")
        self.assertIn("1,5:1", low_rr["reason"])

    @patch("central.agent_runtime._call_agent")
    def test_manager_blocks_trade_plan_when_reviewer_flags_material_issue(self, mocked):
        reviewer_json = json.dumps({
            "status": "review_required",
            "issues": ["Volume e Liquidez sem evidência suficiente."],
            "verified_facts": [],
            "risk_notes": ["Não liberar proposta."],
        })
        proposal = json.dumps({
            "status": "proposta", "direction": "long",
            "entry": 101, "stop_loss": 98, "take_profit": 107,
            "reason": "Teste", "invalidation": "Teste",
            "validation_status": "passed", "reviewer_gate": "clear", "synthesis_gate": "clear",
        })
        def answer(role, task, context, prior=None):
            if role == "Analista de Mercado":
                return {"agent": role, "status": "concluído", "model": "test", "finding": "Análise concluída."}
            if role == "Revisor Cético e de Risco":
                return {"agent": role, "status": "concluído", "model": "test", "finding": reviewer_json}
            return {"agent": role, "status": "concluído", "model": "test", "finding": proposal}
        mocked.side_effect = answer
        with patch("central.agent_runtime.runtime_status", return_value={"configured": True, "model": "test"}):
            with patch("central.agent_runtime.validate_market_snapshot", return_value={"status": "passed", "checks": []}):
                result = generate_multi_agent_review(self._fresh_snapshot())
        self.assertEqual(mocked.call_count, 3)
        self.assertEqual(result["manager"]["trade_plan"]["status"], "sem_entrada")
        self.assertEqual(result["reviewer_gate"]["status"], "blocked")
        self.assertIn("Volume e Liquidez", result["reviewer_gate"]["issues"][0])



    @patch("central.agent_runtime.urlopen")
    def test_retry_after_http_date_is_respected_and_rate_headers_are_captured(self, mocked):
        class Response:
            headers = {
                "x-ratelimit-limit-requests": "100",
                "x-ratelimit-remaining-requests": "90",
                "x-ratelimit-limit-tokens": "8000",
                "x-ratelimit-remaining-tokens": "7000",
            }
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self):
                return json.dumps({"choices":[{"message":{"content":"Análise concluída."}}]}).encode()
        retry_at = datetime.now(timezone.utc) + timedelta(seconds=2)
        retry_header = retry_at.strftime("%a, %d %b %Y %H:%M:%S GMT")
        rate_error = HTTPError(
            "https://api.groq.com", 429, "Too Many Requests",
            {"Retry-After": retry_header}, None
        )
        mocked.side_effect = [rate_error, Response()]
        with patch.dict(os.environ, {"GROQ_API_KEY":"test-secret"}):
            with patch("central.agent_runtime._wait_for_provider_slot"):
                with patch("central.agent_runtime.time.sleep") as sleep_mock:
                    result = _call_agent("Analista Técnico", "Avalie.", {"price":100})
        self.assertEqual(result["status"], "concluído")
        self.assertEqual(mocked.call_count, 2)
        sleep_mock.assert_called_once()
        self.assertGreater(sleep_mock.call_args.args[0], 0)
        self.assertIn("x-ratelimit-remaining-tokens", result["rate_limits"])
        self.assertEqual(result["rate_limits"]["x-ratelimit-remaining-requests"], "90")



    def test_technical_agent_payload_receives_price_action_and_recent_ohlcv(self):
        candles = [{"time": 1700000000 + index * 60, "open": 100 + index, "high": 102 + index, "low": 99 + index, "close": 101 + index, "volume": 10 + index} for index in range(50)]
        snapshot = {"symbol": "BTCUSDT", "market": "Binance Spot", "interval": "1m", "price": 150,
                    "price_action": {"structure": "altista", "breakout": "sem_rompimento_confirmado_no_fechamento"},
                    "chart_candles": candles}
        payload = json.loads(_build_request_payload("test-model", "Analista Técnico", "Avalie a estrutura.", snapshot, [], "system"))
        compact = json.loads(payload["messages"][1]["content"])["snapshot_publico"]
        self.assertEqual(compact["price_action"]["structure"], "altista")
        self.assertEqual(len(compact["chart_candles"]), 40)
        self.assertEqual(compact["chart_candles"][0]["time"], candles[-40]["time"])


if __name__ == "__main__":
    unittest.main()
