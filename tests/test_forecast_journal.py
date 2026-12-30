import unittest

from central.forecast_journal import build_market_forecast


def snapshot():
    return {
        "symbol": "BTCUSDT", "market": "Binance Spot", "interval": "1h",
        "source": "Binance public market-data API",
        "observed_at": "2026-12-28T12:00:00+00:00",
        "last_candle_close_time": "2026-12-28T11:59:59+00:00",
        "price": 100.0, "bias": "neutro",
        "indicators": {"sma20": 99.0, "sma50": 98.0, "rsi14": 52.0},
        "levels": {"support_20": 95.0, "resistance_20": 105.0},
        "liquidity_status": "available",
        "liquidity": {"spread_bps": 1.2},
        "calculation_audit": {
            "method": "RSI14 Wilder",
            "rsi14_close_values": [98.0, 99.0, 100.0],
            "rsi14_gains": [1.0, 1.0],
            "rsi14_losses": [0.0, 0.0],
        },
    }


def review():
    specialists = [
        {"agent": name, "group": "Grupo 1" if i < 3 else "Grupo 2",
         "status": "concluído", "latency_ms": 100, "finding": "Evidência de teste."}
        for i, name in enumerate((
            "Macro e Notícias", "Analista Técnico", "Volume e Liquidez",
            "Gestão de Risco", "Revisor Cético", "Síntese e Relatórios",
        ))
    ]
    manager = {
        "agent": "Gerente-Geral • Orquestrador", "status": "concluído",
        "trade_plan": {
            "status": "proposta", "direction": "long", "entry": 101, "reference_price": 100,
            "stop_loss": 98, "take_profit": 107, "risk_reward": 2.0,
            "reason": "Estrutura validada no teste.", "invalidation": "Perda do suporte.",
        },
    }
    return {
        "provider": "Groq", "model": "test-model",
        "workflow": "test-workflow", "manager": manager,
        "trade_plan": manager["trade_plan"],
        "independent_validation": {"status": "passed", "checks_passed": 10, "checks_failed": 0},
        "reviewer_gate": {"status": "clear"},
        "synthesis_gate": {"status": "clear"},
        "roles": specialists + [manager],
    }


class ForecastJournalTests(unittest.TestCase):
    def test_persists_provider_fallback_and_independent_gate_metadata(self):
        result = review()
        result["roles"][0].update({
            "provider": "Google Gemini", "model": "gemini-3.5-flash-lite",
            "fallback_from": "Google Gemini", "fallback_reason": "HTTP 404",
            "fallback_attempt": "OpenRouter Free",
        })
        result["independent_validation"] = {"status": "passed", "checks_passed": 10, "checks_failed": 0}
        result["reviewer_gate"] = {"status": "clear"}
        result["synthesis_gate"] = {"status": "clear"}
        record = build_market_forecast(snapshot(), result)
        role = record["roles"][0]
        self.assertEqual(role["provider"], "Google Gemini")
        self.assertEqual(role["model"], "gemini-3.5-flash-lite")
        self.assertEqual(role["fallback_attempt"], "OpenRouter Free")
        self.assertEqual(record["independent_validation"]["status"], "passed")
        self.assertEqual(record["reviewer_gate"]["status"], "clear")
        self.assertEqual(record["synthesis_gate"]["status"], "clear")

    def test_persists_exact_market_source_and_market_label(self):
        market_snapshot = snapshot()
        market_snapshot["source"] = "Manual CSV: Quotex"
        market_snapshot["market"] = "Quotex"
        market_snapshot["market_data_source"] = "Manual CSV: Quotex"
        record = build_market_forecast(market_snapshot, review())
        self.assertEqual(record["source"], "Manual CSV: Quotex")
        self.assertEqual(record["market"], "Quotex")
        self.assertEqual(record["market_data_source"], "Manual CSV: Quotex")

    def test_builds_complete_proposal_with_market_and_agent_audit(self):
        record = build_market_forecast(snapshot(), review())
        self.assertEqual(record["kind"], "market_forecast")
        self.assertEqual(record["decision_status"], "proposta")
        self.assertEqual(record["decision"]["direction"], "long")
        self.assertEqual(record["decision"]["risk_reward"], 2.0)
        self.assertEqual(record["reference_price"], 100.0)
        self.assertIn("Wilder", record["calculation_audit"]["method"])
        self.assertEqual(record["specialists_total"], 6)
        self.assertEqual(record["specialists_completed"], 6)
        self.assertEqual(record["evaluation_status"], "pending")
        self.assertEqual(set(record["evaluation"]), {"1h", "4h", "12h", "24h"})

    def test_blocks_proposal_when_independent_validation_or_review_gates_are_missing(self):
        for key, value in (
            ("independent_validation", {"status": "inconclusive"}),
            ("reviewer_gate", {"status": "blocked"}),
            ("synthesis_gate", {"status": "blocked"}),
        ):
            with self.subTest(gate=key):
                result = review()
                result[key] = value
                record = build_market_forecast(snapshot(), result)
                self.assertEqual(record["decision_status"], "sem_entrada")
                self.assertIn("validação independente", record["decision"]["reason"])

    def test_blocks_proposal_when_any_specialist_is_unavailable(self):
        result = review()
        result["roles"][2]["status"] = "indisponível"
        record = build_market_forecast(snapshot(), result)
        self.assertEqual(record["decision_status"], "sem_entrada")
        self.assertIn("seis especialistas", record["decision"]["reason"])
        self.assertIsNone(record["decision"]["entry"])

    def test_blocks_proposal_when_manager_is_unavailable(self):
        result = review()
        result["manager"]["status"] = "indisponível"
        record = build_market_forecast(snapshot(), result)
        self.assertEqual(record["decision_status"], "sem_entrada")
        self.assertIn("Gerente-Geral", record["decision"]["reason"])

    def test_records_sem_entrada_without_inventing_direction_or_levels(self):
        result = review()
        result["trade_plan"] = {"status": "sem_entrada", "reason": "Dados insuficientes."}
        result["manager"]["trade_plan"] = result["trade_plan"]
        record = build_market_forecast(snapshot(), result)
        self.assertEqual(record["decision_status"], "sem_entrada")
        self.assertIsNone(record["decision"]["direction"])
        self.assertIsNone(record["decision"]["entry"])

    def test_blocks_proposal_when_reference_price_or_timestamps_are_missing(self):
        invalid_price = snapshot()
        invalid_price["price"] = float("nan")
        record = build_market_forecast(invalid_price, review())
        self.assertEqual(record["decision_status"], "sem_entrada")
        self.assertIsNone(record["reference_price"])
        self.assertIn("preço de referência", record["decision"]["reason"])
        missing_time = snapshot()
        missing_time.pop("observed_at")
        record = build_market_forecast(missing_time, review())
        self.assertEqual(record["decision_status"], "sem_entrada")
        self.assertIn("timestamps", record["decision"]["reason"])

    def test_still_records_sem_entrada_when_market_reference_data_is_missing(self):
        invalid = snapshot()
        invalid.pop("observed_at")
        invalid.pop("last_candle_close_time")
        invalid["price"] = None
        result = review()
        result["trade_plan"] = {"status": "sem_entrada", "reason": "Dados de mercado incompletos."}
        result["manager"]["trade_plan"] = result["trade_plan"]
        record = build_market_forecast(invalid, result)
        self.assertEqual(record["decision_status"], "sem_entrada")
        self.assertIsNone(record["reference_price"])
        self.assertIsNone(record["observed_at"])


    def test_persists_manual_only_signal_without_upgrading_it_to_a_proposal(self):
        result = review()
        result["trade_plan"] = {"status": "sem_entrada", "reason": "Paper workflow unavailable for this source."}
        result["manager"]["trade_plan"] = result["trade_plan"]
        result["manual_signal"] = {
            "status": "manual_only", "source": "MetaTrader5",
            "direction": "long", "entry": 101, "stop_loss": 98,
            "take_profit": 107, "risk_reward": 2.0,
            "reason": "Estrutura favorável no feed MT5.",
            "invalidation": "Perda do suporte.",
        }
        record = build_market_forecast(snapshot(), result)
        self.assertEqual(record["decision_status"], "sem_entrada")
        self.assertEqual(record["decision"]["direction"], None)
        self.assertEqual(record["manual_signal"]["status"], "manual_only")
        self.assertEqual(record["manual_signal"]["source"], "MetaTrader5")
        self.assertEqual(record["manual_signal"]["entry"], 101.0)
        self.assertEqual(record["manual_signal"]["execution"], "manual_by_CEO_only")


if __name__ == "__main__":
    unittest.main()
