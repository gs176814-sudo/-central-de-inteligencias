import json
import os
import unittest
from unittest.mock import patch

from central.agent_runtime import (
    AgentRuntimeUnavailable, generate_multi_agent_review, runtime_status, _call_agent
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

    @patch("central.agent_runtime._call_agent")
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

    def test_generates_seven_distinct_roles(self, mocked):
        def answer(role, task, context, prior=None):
            return {"agent":role,"status":"concluído","model":"test","finding":"Somente teste."}
        mocked.side_effect = answer
        with patch("central.agent_runtime.runtime_status", return_value={"configured":True,"model":"test"}):
            result = generate_multi_agent_review({"symbol":"BTCUSDT"})
        self.assertEqual(result["total"], 7)
        self.assertEqual(len({x["agent"] for x in result["roles"]}), 7)
        self.assertEqual(result["decision"]["order_execution"], "disabled")


if __name__ == "__main__":
    unittest.main()
