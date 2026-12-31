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
    "Analista de Mercado": "groq",
    "Revisor Cético e de Risco": "gemini",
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
    """Extract only user-facing completion text from compatible provider responses.

    Providers sometimes serialize visible text as a string, typed content parts,
    or an output_text/refusal field. Never expose reasoning/internal channels.
    """
    if not isinstance(data, dict):
        raise ValueError("resposta JSON não é um objeto")
    choices = data.get("choices")
    if not isinstance(choices, list) or not choices:
        raise ValueError("resposta sem choices válidas")

    def visible_text(value: Any) -> str:
        if isinstance(value, str):
            return value.strip()
        if isinstance(value, dict):
            for key in ("text", "output_text"):
                candidate = value.get(key)
                if isinstance(candidate, str) and candidate.strip():
                    return candidate.strip()
            return ""
        if isinstance(value, list):
            parts = []
            for part in value:
                if isinstance(part, str):
                    if part.strip():
                        parts.append(part.strip())
                    continue
                if not isinstance(part, dict):
                    continue
                if part.get("type", "text") not in {"text", "output_text"}:
                    continue
                candidate = part.get("text", part.get("output_text"))
                if isinstance(candidate, str) and candidate.strip():
                    parts.append(candidate.strip())
            return " ".join(parts).strip()
        return ""

    first_shape = None
    for choice in choices:
        if not isinstance(choice, dict):
            continue
        message = choice.get("message")
        if isinstance(message, dict):
            if first_shape is None:
                content = message.get("content")
                first_shape = {
                    "choice_keys": sorted(str(key) for key in choice.keys())[:20],
                    "message_keys": sorted(str(key) for key in message.keys())[:30],
                    "content_type": type(content).__name__,
                    "finish_reason": str(choice.get("finish_reason") or "não informado")[:40],
                }
            result = visible_text(message.get("content"))
            if not result:
                result = visible_text(message.get("output_text"))
            # A refusal is user-facing output, unlike reasoning fields.
            if not result:
                result = visible_text(message.get("refusal"))
            if result:
                return result
        else:
            if first_shape is None:
                first_shape = {
                    "choice_keys": sorted(str(key) for key in choice.keys())[:20],
                    "message_keys": [],
                    "content_type": "missing_message",
                    "finish_reason": str(choice.get("finish_reason") or "não informado")[:40],
                }
        # Older completion-style gateways may return visible text on the choice.
        result = visible_text(choice.get("text"))
        if result:
            return result

    shape = first_shape or {
        "choice_keys": [], "message_keys": [],
        "content_type": "missing", "finish_reason": "não informado",
    }
    raise ValueError(
        "texto final ausente "
        f"(content_type={shape['content_type']}; "
        f"finish_reason={shape['finish_reason']}; "
        f"choice_fields={','.join(shape['choice_keys'])}; "
        f"message_fields={','.join(shape['message_keys'])})"
    )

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
        # A malformed provider completion is safe to retry through the configured
        # free fallback; do not surface an empty assistant message to the CEO.
        retryable = True
    return {"agent": role, "status": "indisponível", "provider": config["label"],
            "model": model, "finding": detail, "retryable": retryable}
