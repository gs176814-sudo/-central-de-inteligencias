"""Provider registry and isolated OpenAI-compatible adapters for the Central.

Credentials are read only from the server environment. No provider receives tools,
broker access, credentials, or permission to execute financial operations.
"""
from __future__ import annotations

import json
import os
import time
from threading import BoundedSemaphore, Lock
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from typing import Any

PROVIDERS = {
    "groq": {
        "label": "Groq",
        "key_env": "GROQ_API_KEY",
        "model_env": "CENTRAL_AI_MODEL",
        "default_model": "openai/gpt-oss-20b",
        "endpoint": "https://api.groq.com/openai/v1/chat/completions",
        "interval": 6.1,
    },
    "gemini": {
        "label": "Google Gemini",
        "key_env": "GEMINI_API_KEY",
        "model_env": "CENTRAL_GEMINI_MODEL",
        "default_model": "gemini-3.5-flash-lite",
        "endpoint": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        "interval": 6.1,
    },
    "sambanova": {
        "label": "SambaNova Cloud",
        "key_env": "SAMBANOVA_API_KEY",
        "model_env": "CENTRAL_SAMBANOVA_MODEL",
        "default_model": "gpt-oss-120b",
        "endpoint": "https://api.sambanova.ai/v1/chat/completions",
        "interval": 6.1,
    },
    "cloudflare": {
        "label": "Cloudflare Workers AI",
        "key_env": "CLOUDFLARE_API_TOKEN",
        "model_env": "CENTRAL_CLOUDFLARE_MODEL",
        "default_model": "@cf/meta/llama-3.1-8b-instruct",
        "endpoint": "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1/chat/completions",
        "interval": 1.1,
    },
    "openrouter": {
        "label": "OpenRouter (fallback)",
        "key_env": "OPENROUTER_API_KEY",
        "model_env": "CENTRAL_OPENROUTER_MODEL",
        "default_model": "openrouter/free",
        "endpoint": "https://openrouter.ai/api/v1/chat/completions",
        "interval": 6.1,
    },
}

ROLE_DEFAULTS = {
    "Macro e Notícias": "gemini",
    "Analista Técnico": "groq",
    "Volume e Liquidez": "gemini",
    "Gestão de Risco": "gemini",
    "Revisor Cético": "gemini",
    "Síntese e Relatórios": "groq",
    "Gerente-Geral • Orquestrador": "groq",
}

_LIMITERS = {
    name: {"lock": Lock(), "semaphore": BoundedSemaphore(1), "last": 0.0}
    for name in PROVIDERS
}


def configured_provider_names() -> list[str]:
    result = []
    for name, config in PROVIDERS.items():
        if not os.getenv(config["key_env"], "").strip():
            continue
        if name == "cloudflare" and not os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip():
            continue
        result.append(name)
    return result


def provider_status() -> dict[str, Any]:
    configured = configured_provider_names()
    return {
        "configured": bool(configured),
        "providers": [
            {
                "id": name,
                "name": PROVIDERS[name]["label"],
                "configured": True,
                "model": os.getenv(PROVIDERS[name]["model_env"], PROVIDERS[name]["default_model"]).strip(),
            }
            for name in configured
        ],
        "missing_requirements": [
            "CLOUDFLARE_ACCOUNT_ID"
            for name in ("cloudflare",)
            if os.getenv("CLOUDFLARE_API_TOKEN", "").strip()
            and not os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
        ],
    }


def provider_model(provider: str) -> str:
    config = PROVIDERS[provider]
    return os.getenv(config["model_env"], config["default_model"]).strip() or config["default_model"]


def resolve_provider(role: str) -> str | None:
    """Select configured role provider, then safe configured fallbacks."""
    override_name = "CENTRAL_AGENT_PROVIDER_" + "".join(
        char if char.isalnum() else "_" for char in role.upper()
    )
    requested = os.getenv(override_name, ROLE_DEFAULTS.get(role, "groq")).strip().lower()
    available = configured_provider_names()
    if requested in available:
        return requested
    if "groq" in available:
        return "groq"
    for candidate in ("gemini", "sambanova", "cloudflare", "openrouter"):
        if candidate in available:
            return candidate
    return None


def _response_text(data: Any) -> str:
    """Extract only user-facing completion text from an OpenAI-compatible response.

    Deliberately ignore reasoning/internal channels: they are not a substitute for
    a final answer and must never be surfaced as if they were one.
    """
    if not isinstance(data, dict):
        raise ValueError("resposta JSON não é um objeto")
    choices = data.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        raise ValueError("resposta sem choices válidas")
    choice = choices[0]
    message = choice.get("message")
    if not isinstance(message, dict):
        legacy_text = choice.get("text")
        if isinstance(legacy_text, str) and legacy_text.strip():
            return legacy_text.strip()
        raise ValueError("resposta sem message válida")
    content = message.get("content")
    if isinstance(content, str):
        result = content.strip()
    elif isinstance(content, list):
        parts = []
        for part in content:
            if not isinstance(part, dict):
                continue
            text = part.get("text")
            if isinstance(text, str) and part.get("type", "text") in {"text", "output_text"}:
                if text.strip():
                    parts.append(text.strip())
        result = "\\n".join(parts).strip()
    else:
        result = ""
    # Some compatible gateways populate the legacy completion field on a
    # chat-completion choice. Accept it only as visible completion text.
    if not result and isinstance(choice.get("text"), str):
        result = choice["text"].strip()
    if not result:
        finish_reason = str(choice.get("finish_reason") or "não informado")[:40]
        raise ValueError(f"texto final ausente (finish_reason={finish_reason})")
    return result


def call_compatible(provider: str, payload: bytes, role: str, model: str) -> dict[str, Any]:
    """Call one provider with isolated pacing and normalized, secret-free results."""
    config = PROVIDERS[provider]
    api_key = os.getenv(config["key_env"], "").strip()
    if not api_key:
        return {"agent": role, "status": "indisponível", "provider": config["label"],
                "model": model, "finding": "Credencial do provedor não configurada no servidor."}
    endpoint = config["endpoint"]
    if provider == "cloudflare":
        account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
        if not account_id:
            return {"agent": role, "status": "indisponível", "provider": config["label"],
                    "model": model, "finding": "CLOUDFLARE_ACCOUNT_ID não configurado."}
        endpoint = endpoint.format(account_id=account_id)
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "CentralDeInteligencias/0.2",
    }
    if provider == "openrouter":
        headers["HTTP-Referer"] = "https://central-de-inteligencias-2vea.onrender.com"
        headers["X-Title"] = "Central de Inteligencias"
    try:
        body = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {"agent": role, "status": "indisponível", "provider": config["label"],
                "model": model, "finding": "Payload interno inválido; chamada não enviada."}
    # These fields are Groq-specific; normalize limits for OpenAI-compatible APIs.
    body.pop("reasoning_effort", None)
    body.pop("include_reasoning", None)
    if "max_completion_tokens" in body:
        body["max_tokens"] = body.pop("max_completion_tokens")
    body["model"] = model
    payload = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    request = Request(endpoint, data=payload, headers=headers, method="POST")
    limiter = _LIMITERS[provider]
    try:
        with limiter["semaphore"]:
            with limiter["lock"]:
                delay = config["interval"] - (time.monotonic() - limiter["last"])
                if delay > 0:
                    time.sleep(delay)
                limiter["last"] = time.monotonic()
            with urlopen(request, timeout=35) as response:
                response_headers = getattr(response, "headers", None)
                data = json.loads(response.read().decode("utf-8"))
        finding = _response_text(data)
        usage = data.get("usage") if isinstance(data, dict) else {}
        token_usage = {
            key: usage.get(key) for key in ("prompt_tokens", "completion_tokens", "total_tokens")
            if isinstance(usage, dict) and isinstance(usage.get(key), int)
        }
        rate_limits = {}
        for name in (
            "x-ratelimit-limit-requests", "x-ratelimit-remaining-requests",
            "x-ratelimit-limit-tokens", "x-ratelimit-remaining-tokens",
            "x-ratelimit-reset-requests", "x-ratelimit-reset-tokens",
        ):
            value = response_headers.get(name) if response_headers is not None else None
            if value is not None:
                rate_limits[name] = str(value)[:40]
        return {
            "agent": role, "status": "concluído", "provider": config["label"],
            "model": model, "finding": finding, "rate_limits": rate_limits,
            "token_usage": token_usage,
        }
    except HTTPError as exc:
        detail = (
            "Limite de uso do provedor atingido (HTTP 429)."
            if exc.code == 429 else
            "O provedor recusou o tamanho da requisição (HTTP 413)."
            if exc.code == 413 else
            f"O provedor retornou HTTP {exc.code}."
        )
        retryable = exc.code in {408, 425, 429} or 500 <= exc.code <= 599
        fallback_eligible = retryable or exc.code in {401, 402, 403, 404}
        return {"agent": role, "status": "indisponível", "provider": config["label"],
                "model": model, "finding": detail, "retryable": retryable,
                "fallback_eligible": fallback_eligible}
    except json.JSONDecodeError:
        detail = "O provedor retornou JSON inválido; nenhuma conclusão foi gerada."
        retryable = False
    except (URLError, TimeoutError, OSError) as exc:
        detail = f"Falha de rede ({type(exc).__name__}); nenhuma conclusão foi gerada."
        retryable = True
    except (ValueError, KeyError, TypeError, IndexError) as exc:
        detail = f"Resposta incompatível com o formato esperado ({str(exc)[:120]})."
        retryable = False
    return {"agent": role, "status": "indisponível", "provider": config["label"],
            "model": model, "finding": detail, "retryable": retryable}
