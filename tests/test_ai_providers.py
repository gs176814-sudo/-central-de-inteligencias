import json
import os
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from central.ai_providers import (
    call_compatible, configured_provider_names, provider_status, resolve_provider, provider_model, _response_text,
)


class AIProviderRegistryTests(unittest.TestCase):
    def test_role_routes_to_gemini_when_configured(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "private-test-key"}, clear=True):
            self.assertEqual(resolve_provider("Macro e Notícias"), "gemini")

    def test_general_manager_routes_to_groq_when_configured(self):
        with patch.dict(os.environ, {
            "GROQ_API_KEY": "private-test-key",
            "GEMINI_API_KEY": "private-test-key",
            "SAMBANOVA_API_KEY": "private-test-key",
            "OPENROUTER_API_KEY": "private-test-key",
        }, clear=True):
            self.assertEqual(resolve_provider("Gerente-Geral • Orquestrador"), "groq")

    def test_risk_management_routes_to_gemini_when_configured(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "private-test-key"}, clear=True):
            self.assertEqual(resolve_provider("Gestão de Risco"), "gemini")

    def test_gemini_default_uses_current_free_tier_flash_lite(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "private-test-key"}, clear=True):
            self.assertEqual(provider_model("gemini"), "gemini-3.5-flash-lite")

    def test_volume_and_liquidity_routes_to_gemini_when_configured(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "private-test-key"}, clear=True):
            self.assertEqual(resolve_provider("Volume e Liquidez"), "gemini")

    def test_unconfigured_role_falls_back_to_groq(self):
        with patch.dict(os.environ, {"GROQ_API_KEY": "private-test-key"}, clear=True):
            self.assertEqual(resolve_provider("Macro e Notícias"), "groq")
            self.assertEqual(resolve_provider("Analista Técnico"), "groq")

    def test_cloudflare_requires_account_id_as_well_as_token(self):
        with patch.dict(os.environ, {"CLOUDFLARE_API_TOKEN": "private-test-key"}, clear=True):
            self.assertNotIn("cloudflare", configured_provider_names())
            self.assertIn("CLOUDFLARE_ACCOUNT_ID", provider_status()["missing_requirements"])

    @patch("central.ai_providers.urlopen")
    def test_recoverable_model_and_payment_http_errors_allow_free_fallback(self, mocked):
        payload = json.dumps({"messages": [{"role": "user", "content": "Teste"}]}).encode()
        with patch.dict(os.environ, {"GEMINI_API_KEY": "private-test-key"}, clear=True):
            with patch("central.ai_providers.time.sleep"):
                for code in (402, 404):
                    mocked.side_effect = HTTPError(
                        "https://generativelanguage.googleapis.com", code,
                        "Recoverable provider error", {}, None
                    )
                    result = call_compatible("gemini", payload, "Macro e Notícias", "gemini-3.5-flash-lite")
                    self.assertTrue(result["fallback_eligible"])
                    self.assertFalse(result["retryable"])
                    self.assertNotIn("private-test-key", json.dumps(result))

    @patch("central.ai_providers.urlopen")
    def test_compatible_call_normalizes_payload_and_never_returns_secret(self, mocked):
        class Response:
            headers = {"x-ratelimit-remaining-requests": "7"}
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self):
                return json.dumps({
                    "choices": [{"message": {"content": "Dados insuficientes."}}],
                    "usage": {"total_tokens": 23},
                }).encode("utf-8")

        mocked.return_value = Response()
        secret = "private-test-key"
        payload = json.dumps({
            "model": "gemini-3.5-flash-lite",
            "max_completion_tokens": 1200,
            "reasoning_effort": "low",
            "include_reasoning": False,
            "messages": [{"role": "user", "content": "Teste"}],
        }).encode("utf-8")
        with patch.dict(os.environ, {"GEMINI_API_KEY": secret}, clear=True):
            result = call_compatible("gemini", payload, "Macro e Notícias", "gemini-3.5-flash-lite")
        self.assertEqual(result["status"], "concluído")
        self.assertEqual(result["provider"], "Google Gemini")
        self.assertNotIn(secret, json.dumps(result))
        sent = json.loads(mocked.call_args.args[0].data)
        self.assertEqual(sent["max_tokens"], 1200)
        self.assertNotIn("max_completion_tokens", sent)
        self.assertNotIn("reasoning_effort", sent)
        self.assertNotIn("include_reasoning", sent)
        self.assertEqual(result["rate_limits"]["x-ratelimit-remaining-requests"], "7")

    @patch("central.ai_providers.urlopen")
    def test_malformed_empty_provider_content_is_retryable_for_free_fallback(self, mocked):
        class Response:
            headers = {}
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self):
                return json.dumps({"choices": [{"message": {"role": "assistant", "content": None}}]}).encode()

        mocked.return_value = Response()
        with patch.dict(os.environ, {"GROQ_API_KEY": "private-test-key"}, clear=True):
            with patch("central.ai_providers.time.sleep"):
                result = call_compatible(
                    "groq", b'{"messages":[{"role":"user","content":"Teste"}]}',
                    "Gerente-Geral • Orquestrador", "openai/gpt-oss-20b"
                )
        self.assertEqual(result["status"], "indisponível")
        self.assertTrue(result["retryable"])
        self.assertIn("texto final ausente", result["finding"])
        self.assertNotIn("private-test-key", json.dumps(result))

    def test_response_text_accepts_plain_string_and_text_parts(self):
        self.assertEqual(_response_text({"choices":[{"message":{"content":"  conclusão  "}}]}), "conclusão")
        self.assertEqual(_response_text({"choices":[{"message":{"content":[
            {"type":"text","text":"Parte 1"},{"type":"output_text","text":"Parte 2"}
        ]}}]}), "Parte 1 Parte 2")

    def test_response_text_ignores_reasoning_without_final_answer(self):
        payload = {"choices":[{"message":{"content":None,"reasoning":"conteúdo interno"},"finish_reason":"length"}]}
        with self.assertRaisesRegex(ValueError, "texto final ausente"):
            _response_text(payload)

    def test_response_text_rejects_non_text_content_parts(self):
        payload = {"choices":[{"message":{"content":[{"type":"image","text":"não usar"}]}}]}
        with self.assertRaisesRegex(ValueError, "texto final ausente"):
            _response_text(payload)

    def test_response_text_accepts_legacy_choice_text(self):
        self.assertEqual(_response_text({"choices":[{"text":"resposta legada"}]}), "resposta legada")


    def test_response_text_accepts_object_output_text_and_refusal(self):
        self.assertEqual(_response_text({"choices":[{"message":{"content":{"text":" resposta objeto "}}}]}), "resposta objeto")
        self.assertEqual(_response_text({"choices":[{"message":{"output_text":"resposta alternativa"}}]}), "resposta alternativa")
        self.assertEqual(_response_text({"choices":[{"message":{"content":None,"refusal":"Não posso atender."}}]}), "Não posso atender.")

    def test_response_text_skips_empty_choice_and_uses_next_visible_answer(self):
        payload = {"choices":[
            {"message":{"content":None,"reasoning":"não expor"}},
            {"message":{"content":[{"type":"text","text":"resposta da segunda escolha"}]}},
        ]}
        self.assertEqual(_response_text(payload), "resposta da segunda escolha")

    def test_response_text_diagnostics_describe_shape_without_leaking_reasoning(self):
        payload = {"choices":[{"message":{"content":None,"reasoning":"segredo interno"},"finish_reason":"length"}]}
        with self.assertRaises(ValueError) as raised:
            _response_text(payload)
        detail = str(raised.exception)
        self.assertIn("content_type=NoneType", detail)
        self.assertIn("finish_reason=length", detail)
        self.assertNotIn("segredo interno", detail)

if __name__ == "__main__":
    unittest.main()
