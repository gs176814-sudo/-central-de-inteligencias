import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from central.server import app, configured_store, _parse_manager_market_request


TOKEN = "test-token-that-is-long-enough-123456"


class ManagerChatApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "CENTRAL_API_TOKEN": TOKEN,
            "CENTRAL_DATABASE_PATH": str(Path(self.temp.name) / "manager-chat.sqlite3"),
        }, clear=True)
        self.env.start()
        self.client = TestClient(app, base_url="https://example.test")
        self.headers = {"Authorization": "Bearer " + TOKEN}
        self.conversation_id = "conversation-test-001"

    def tearDown(self):
        self.client.close()
        self.env.stop()
        self.temp.cleanup()

    def test_chat_persists_user_and_manager_reply_without_changing_snapshot_revision(self):
        configured_store().create_record("projects", {
            "name": "Central de Inteligências",
            "goal": "Coordenar agentes e entregar relatórios ao CEO.",
        })
        initial = self.client.get("/api/snapshot", headers=self.headers)
        self.assertEqual(initial.status_code, 200)
        initial_revision = initial.json()["revision"]

        provider_result = {
            "agent": "Gerente-Geral • Orquestrador",
            "status": "concluído",
            "provider": "Groq",
            "model": "test-model",
            "finding": "Recebi sua solicitação. Vou separar evidências, riscos e próximos passos.",
        }
        with patch("central.server.resolve_provider", return_value="groq"), \
             patch("central.server.provider_model", return_value="test-model"), \
             patch("central.server.call_compatible", return_value=provider_result) as call:
            response = self.client.post(
                "/api/chat",
                json={"conversation_id": self.conversation_id, "message": "Analise a prioridade do projeto."},
                headers=self.headers,
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "completed")
        self.assertEqual(response.json()["provider"], "Groq")
        self.assertEqual(call.call_args.args[0], "groq")
        provider_payload = json.loads(call.call_args.args[1].decode("utf-8"))
        context_message = provider_payload["messages"][1]["content"]
        self.assertIn("CONTEXTO INTERNO DA CENTRAL", context_message)
        self.assertIn("Central de Inteligências", context_message)
        self.assertIn("Coordenar agentes", context_message)

        history = self.client.get(
            "/api/chat/history",
            params={"conversation_id": self.conversation_id},
            headers=self.headers,
        )
        self.assertEqual(history.status_code, 200)
        items = history.json()["items"]
        self.assertEqual([item["role"] for item in items], ["user", "assistant"])
        self.assertEqual(items[0]["content"], "Analise a prioridade do projeto.")
        self.assertIn("evidências", items[1]["content"])

        after = self.client.get("/api/snapshot", headers=self.headers)
        self.assertEqual(after.json()["revision"], initial_revision)
        audit = configured_store().audit_events()
        self.assertEqual(
            [event["event"] for event in audit],
            ["created", "manager_chat_message_created", "manager_chat_message_created"],
        )

    def test_manager_market_request_parses_base_quote_and_timeframe(self):
        parsed = _parse_manager_market_request(
            "BNB BRL, procure oportunidades no gráfico e nos candles em 4h"
        )
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["requested_symbol"], "BNB/BRL")
        self.assertEqual(parsed["interval"], "4h")
        natural_language_pair = _parse_manager_market_request(
            "Faça uma análise do BTC/USDT e me traga entrada e stop."
        )
        self.assertEqual(natural_language_pair["requested_symbol"], "BTC/USDT")
        whitespace_pair = _parse_manager_market_request("Analise BNB BRL e procure oportunidades")
        self.assertEqual(whitespace_pair["requested_symbol"], "BNB/BRL")
        self.assertEqual(
            parsed["candidates"],
            [
                ("binance_spot", "BNBBRL"),
                ("okx_spot", "BNB-BRL"),
                ("kraken_spot", "BNBBRL"),
            ],
        )

    def test_manager_market_parser_routes_eurusd_to_forex_and_scans_multiple_timeframes(self):
        parsed = _parse_manager_market_request("EURUSD procura oportunidades")
        self.assertEqual(parsed["market_type"], "forex")
        self.assertEqual(parsed["asset_class"], "forex")
        self.assertEqual(parsed["requested_symbol"], "EUR/USD")
        self.assertEqual(parsed["candidates"], [("mt5", "EURUSD")])
        self.assertEqual(parsed["scan_intervals"], ["15m", "1h", "4h", "1d"])
        self.assertEqual(parsed["interval"], "15m")

    def test_manager_market_parser_routes_iq_option_to_binary_chart_profile(self):
        parsed = _parse_manager_market_request("EURUSD procura oportunidades na IQ Option")
        self.assertEqual(parsed["market_type"], "forex")
        self.assertEqual(parsed["platform_mode"], "binary_options")
        self.assertEqual(parsed["venue"], "IQ Option")
        self.assertEqual(parsed["candidates"], [("manual_csv", "EURUSD")])
        self.assertEqual(parsed["scan_intervals"], ["1m", "5m", "15m", "30m"])

    def test_binary_options_request_requires_explicit_platform(self):
        parsed = _parse_manager_market_request("EURUSD oportunidades em opções binárias")
        self.assertTrue(parsed["needs_platform"])
        self.assertEqual(parsed["requested_symbol"], "EUR/USD")

    def test_manager_chat_scans_forex_timeframes_with_one_agent_review(self):
        timeframe_context = [
            {"interval": interval, "bias": "altista", "price": 1.08,
             "indicators": {"rsi14": 54}, "levels": {},
             "price_action": {"structure": "higher_highs", "last_candle_read": "bullish"}}
            for interval in ["5m", "15m", "1h", "4h", "1d"]
        ]
        snapshot = {
            "symbol": "EURUSD", "market_data_source": "MetaTrader5",
            "platform_mode": "forex_chart", "interval": "15m",
            "price": 1.08, "bias": "altista", "multi_timeframe_context": timeframe_context,
        }
        review = {"trade_plan": {"status": "sem_entrada", "opportunity_grade": "neutra",
                                 "reason": "Aguardar confirmação."},
                  "manager_report": "Cenário neutro."}
        with patch("central.server._collect_multi_timeframe_context",
                   return_value=(timeframe_context, [])) as collect, \
             patch("central.server._build_market_agent_review",
                   return_value=(snapshot, review)) as build, \
             patch("central.server._format_manager_market_review", return_value="Scan multi-timeframe concluído."):
            response = self.client.post(
                "/api/chat",
                json={"conversation_id": self.conversation_id, "message": "EURUSD procura oportunidades"},
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["route"], "forex_multi_timeframe_scan")
        self.assertEqual(response.json()["scanned_intervals"], ["5m", "15m", "1h", "4h", "1d"])
        collect.assert_called_once()
        self.assertEqual(build.call_args.kwargs["interval"] if "interval" in build.call_args.kwargs else build.call_args.args[1], "15m")
        self.assertEqual(build.call_args.kwargs["platform_mode"], "forex_chart")

    def test_manager_market_parser_routes_simulated_entry_requests(self):
        parsed = _parse_manager_market_request(
            "BTC/USDT. Faça uma entrada no modo simulado com stop loss e stop gain."
        )
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["market_type"], "spot")
        self.assertEqual(parsed["requested_symbol"], "BTC/USDT")
        self.assertFalse(parsed["needs_symbol"])

    def test_manager_market_parser_requests_symbol_for_generic_futures_scan(self):
        parsed = _parse_manager_market_request(
            "Procure oportunidades no mercado Futures da Binance"
        )
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["market_type"], "futures")
        self.assertTrue(parsed["needs_symbol"])

    def test_manager_market_parser_routes_explicit_futures_contract_separately(self):
        parsed = _parse_manager_market_request(
            "Analise BTC/USDT no mercado Futures da Binance"
        )
        self.assertEqual(parsed["market_type"], "futures")
        self.assertEqual(parsed["futures_symbol"], "BTCUSDT")
        self.assertEqual(parsed["candidates"], [])

    def test_manager_market_parser_maps_btcbrl_to_btcusdt_futures_contract(self):
        parsed = _parse_manager_market_request(
            "Analise BTC/BRL no mercado Futures da Binance"
        )
        self.assertEqual(parsed["market_type"], "futures")
        self.assertEqual(parsed["futures_symbol"], "BTCUSDT")
        self.assertIn("não oferece BTCBRL", parsed["contract_mapping_note"])

    def test_generic_opportunity_request_does_not_fall_back_to_stale_snapshot(self):
        response = self.client.post(
            "/api/chat",
            json={"conversation_id": self.conversation_id, "message": "Alguma oportunidade?"},
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["route"], "market_analysis_help")
        self.assertIn("snapshot antigo", response.json()["message"]["content"])

    def test_futures_chat_returns_derivatives_context_without_spot_fallback(self):
        context = {
            "status": "available", "observed_at": "2026-12-31T16:00:00+00:00",
            "mark_price": 90000.0, "index_price": 89990.0, "mark_index_basis_pct": 0.011,
            "last_funding_rate_pct": 0.01, "funding_bias": "longs_pay_shorts",
            "open_interest_contracts": 123.0, "open_interest_notional_usdt_estimate": 11070000.0,
            "order_book": {"spread_bps": 0.8, "bid_depth_quote_1pct": 1000000,
                           "ask_depth_quote_1pct": 900000, "depth_imbalance": 0.0526},
            "ticker_24h": {"price_change_pct": 1.2, "quote_volume_usdt": 500000000,
                           "trade_count": 100000},
            "limitations": ["Snapshot público."],
        }
        with patch("central.server.fetch_futures_context", return_value=context) as fetch, \
             patch("central.server.fetch_futures_technical_context", return_value={
                 "status": "available", "timeframes": {
                     "1h": {"last_price": 90000, "bias": "altista", "sma20": 89900,
                            "sma50": 89500, "rsi14": 58, "atr14": 250,
                            "volume_vs_avg20": 1.4, "taker_buy_ratio": 0.62,
                            "support_20": 89000, "resistance_20": 90500}
                 }, "errors": []
             }):
            response = self.client.post(
                "/api/chat",
                json={"conversation_id": self.conversation_id,
                      "message": "Analise BTC/USDT no mercado Futures da Binance"},
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["route"], "futures_context")
        self.assertEqual(response.json()["market_data_source"], "Binance USD-M Futures")
        self.assertEqual(fetch.call_args.args, ("BTCUSDT",))
        self.assertIn("ANÁLISE TÉCNICA MULTITIMEFRAME", response.json()["message"]["content"])
        self.assertNotIn("Binance Spot", response.json()["message"]["content"])

    def test_manager_chat_runs_market_engine_without_manual_guided_steps(self):
        snapshot = {
            "symbol": "BNBBRL", "market": "Binance Spot",
            "market_data_source": "Binance Spot", "interval": "1h",
            "price": 600.0, "bias": "altista",
            "indicators": {
                "sma20": 598.0, "sma50": 590.0, "rsi14": 57.0,
                "volume_vs_avg20": 1.4, "taker_buy_ratio_20": 0.53,
            },
            "technical_evidence": {
                "status": "validated", "sample_size": 100,
                "ohlc_validation": "passed", "chronological_order": "strictly_increasing",
                "continuity_status": "continuous",
            },
            "volume_evidence": {"status": "available"},
            "liquidity": {
                "spread_bps": 4.2, "bid_depth_quote_1pct": 120000,
                "ask_depth_quote_1pct": 110000,
            },
            "chart_candles": [{"time": index} for index in range(80)],
            "limitations": ["Amostra sintética usada somente neste teste."],
        }
        review = {
            "manager_report": "A estrutura é positiva, mas aguarde confirmação.",
            "trade_plan": {"status": "sem_entrada", "reason": "Confirmação insuficiente."},
            "roles": [{"agent": f"Especialista {i}", "status": "concluído", "finding": "Revisão concluída."}
                      for i in range(1, 8)],
        }
        with patch("central.server._build_market_agent_review", return_value=(snapshot, review)) as run:
            response = self.client.post(
                "/api/chat",
                json={
                    "conversation_id": self.conversation_id,
                    "message": "BNB/BRL, procure oportunidades no gráfico e nos candles",
                },
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["route"], "market_analysis")
        self.assertEqual(data["market_data_source"], "Binance Spot")
        self.assertEqual(run.call_args.args, ("BNBBRL", "1h", 100))
        self.assertEqual(run.call_args.kwargs["source"], "binance_spot")
        self.assertIn("candles entregues para visualização: 80", data["message"]["content"])
        self.assertIn("REVISÃO DOS PAPÉIS ESPECIALIZADOS", data["message"]["content"])
        self.assertIn("SEM ENTRADA", data["message"]["content"])
        self.assertIn("Gráfico/estrutura", data["message"]["content"])
        self.assertNotIn("Use o Assistente de análise guiada", data["message"]["content"])

    def test_manager_market_chat_tries_other_venue_without_mixing_sources(self):
        from fastapi import HTTPException

        snapshot = {
            "symbol": "BNB-BRL", "market_data_source": "OKX Spot", "interval": "1h",
            "price": 600.0, "bias": "neutro", "indicators": {},
            "technical_evidence": {"sample_size": 100, "ohlc_validation": "passed"},
            "volume_evidence": {"status": "available"}, "liquidity": {},
            "chart_candles": [], "limitations": [],
        }
        review = {"manager_report": "Sem vantagem clara.", "trade_plan": {"status": "sem_entrada"}}
        with patch(
            "central.server._build_market_agent_review",
            side_effect=[HTTPException(status_code=502, detail="Par não disponível na Binance."),
                         (snapshot, review)],
        ) as run:
            response = self.client.post(
                "/api/chat",
                json={"conversation_id": self.conversation_id,
                      "message": "BNB BRL procure oportunidades"},
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["market_data_source"], "OKX Spot")
        self.assertEqual(run.call_count, 2)
        self.assertEqual(run.call_args_list[0].args[0], "BNBBRL")
        self.assertEqual(run.call_args_list[1].args[0], "BNB-BRL")
        self.assertEqual(run.call_args_list[1].kwargs["source"], "okx_spot")

    def test_chat_history_is_isolated_by_conversation(self):
        store = configured_store()
        store.list_chat_messages(self.conversation_id)
        store.create_chat_message(self.conversation_id, "user", "Mensagem da conversa A.")
        other_id = "conversation-test-002"
        store.create_chat_message(other_id, "user", "Mensagem da conversa B.")

        response = self.client.get(
            "/api/chat/history",
            params={"conversation_id": self.conversation_id},
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["content"] for item in response.json()["items"]],
                         ["Mensagem da conversa A."])

    def test_chat_records_user_message_when_no_provider_is_configured(self):
        with patch("central.server.resolve_provider", return_value=None):
            response = self.client.post(
                "/api/chat",
                json={"conversation_id": self.conversation_id, "message": "Olá, gerente."},
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "unavailable")
        history = self.client.get(
            "/api/chat/history",
            params={"conversation_id": self.conversation_id},
            headers=self.headers,
        )
        self.assertEqual([item["role"] for item in history.json()["items"]],
                         ["user", "assistant"])
        self.assertEqual(history.json()["items"][1]["status"], "unavailable")

    def test_chat_requires_ceo_authentication(self):
        response = self.client.post(
            "/api/chat",
            json={"conversation_id": self.conversation_id, "message": "Olá."},
        )
        self.assertEqual(response.status_code, 401)

    def test_chat_validates_conversation_id_and_message_length(self):
        invalid_id = self.client.post(
            "/api/chat", json={"conversation_id": "bad", "message": "Olá."},
            headers=self.headers,
        )
        self.assertEqual(invalid_id.status_code, 422)
        empty_message = self.client.post(
            "/api/chat", json={"conversation_id": self.conversation_id, "message": "   "},
            headers=self.headers,
        )
        self.assertEqual(empty_message.status_code, 422)


if __name__ == "__main__":
    unittest.main()
