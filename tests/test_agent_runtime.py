import json
import os
import unittest
from urllib.error import HTTPError
from unittest.mock import patch

from central.agent_runtime import (
    AgentRuntimeUnavailable, generate_multi_agent_review, runtime_status, _call_agent,
    MAX_REQUEST_BYTES, MAX_USER_CONTENT_BYTES,
)


class AgentRuntimeTests(unittest.TestCase):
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
            result = _call_agent("Analista Técnico", "Avalie.", {"price":100})
        self.assertEqual(result["status"], "concluído")
        self.assertNotIn("test-secret", json.dumps(result))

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
            result = _call_agent("Analista Técnico", "Avalie.", huge_snapshot,
                                 [{"agent":"A", "finding":"F" * 10000}] * 7)
        self.assertEqual(result["status"], "concluído")
        request = mocked.call_args.args[0]
        self.assertLessEqual(len(request.data), MAX_REQUEST_BYTES)
        body = json.loads(request.data)
        user = json.loads(body["messages"][1]["content"])
        self.assertLessEqual(len(body["messages"][1]["content"].encode("utf-8")),
                             MAX_USER_CONTENT_BYTES)
        self.assertNotIn("observations", json.dumps(user))
        self.assertLessEqual(len(user["snapshot_publico"]["official_news"]["items"]), 2)

    @patch("central.agent_runtime.urlopen")
    def test_http_413_has_specific_provider_message(self, mocked):
        mocked.side_effect = HTTPError("https://api.groq.com", 413, "Payload Too Large", {}, None)
        with patch.dict(os.environ, {"GROQ_API_KEY":"test-secret"}):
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
        self.assertEqual(result["status"],"not_configured")

    @patch("central.agent_runtime.time.sleep")
    @patch("central.agent_runtime._call_agent")
    def test_generates_seven_distinct_roles_serially(self, mocked, sleep_mock):
        def answer(role, task, context, prior=None):
            return {"agent":role,"status":"concluído","model":"test","finding":"Somente teste."}
        mocked.side_effect = answer
        with patch("central.agent_runtime.runtime_status", return_value={"configured":True,"model":"test"}):
            result = generate_multi_agent_review({"symbol":"BTCUSDT"})
        self.assertEqual(result["total"], 7)
        self.assertEqual(len({x["agent"] for x in result["roles"]}), 7)
        self.assertEqual(result["decision"]["order_execution"], "disabled")
        self.assertEqual(mocked.call_count, 7)
        self.assertGreaterEqual(sleep_mock.call_count, 6)


if __name__ == "__main__":
    unittest.main()
