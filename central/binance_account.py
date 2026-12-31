"""Binance Spot account reader using read-only signed endpoints only."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from typing import Any

BASE_URL = "https://api-gcp.binance.com"


class BinanceAccountUnavailable(RuntimeError):
    pass


def account_connection_status() -> dict[str, Any]:
    return {
        "configured": bool(os.getenv("BINANCE_API_KEY", "").strip()
                           and os.getenv("BINANCE_API_SECRET", "").strip()),
        "mode": "read_only",
        "exchange": "Binance Spot",
        "note": "A leitura privada depende da elegibilidade da conta e região. Confirme com o suporte oficial antes de criar ou inserir credenciais; não contorne bloqueios.",
    }


def _exchange_http_error(exc: HTTPError) -> str:
    """Expose only Binance's structured error code/message, never request headers or URL."""
    detail = ""
    try:
        raw = exc.read(4096)
        payload = json.loads(raw.decode("utf-8")) if raw else None
        if isinstance(payload, dict):
            code = payload.get("code")
            message = payload.get("msg")
            parts = []
            if isinstance(code, (int, str)):
                parts.append(f"código {code}")
            if isinstance(message, str):
                safe_message = " ".join(message.split())[:300]
                if safe_message:
                    parts.append(safe_message)
            if parts:
                detail = " — " + ": ".join(parts)
    except (OSError, UnicodeDecodeError, ValueError, TypeError):
        pass

    if exc.code == 451:
        return (
            "Binance bloqueou a solicitação com HTTP 451"
            f"{detail}. Não tente contornar uma restrição geográfica; "
            "confirme a elegibilidade da conta/região com o suporte oficial da Binance."
        )
    if exc.code in {401, 403}:
        return (
            f"Binance recusou a solicitação com HTTP {exc.code}"
            f"{detail}. Verifique permissão USER_DATA somente leitura e restrições de IP."
        )
    return f"Binance respondeu HTTP {exc.code}{detail}."


def fetch_spot_account(api_key: str | None = None, api_secret: str | None = None) -> dict[str, Any]:
    api_key = (api_key if api_key is not None else os.getenv("BINANCE_API_KEY", "")).strip()
    secret = (api_secret if api_secret is not None else os.getenv("BINANCE_API_SECRET", "")).strip()
    if not api_key or not secret:
        raise BinanceAccountUnavailable("Configure BINANCE_API_KEY e BINANCE_API_SECRET no Render.")
    params = {"timestamp": int(time.time() * 1000), "recvWindow": 5000}
    query = urlencode(params)
    signature = hmac.new(secret.encode("utf-8"), query.encode("utf-8"), hashlib.sha256).hexdigest()
    request = Request(
        f"{BASE_URL}/api/v3/account?{query}&signature={signature}",
        headers={"X-MBX-APIKEY": api_key, "User-Agent": "CentralDeInteligencias/0.1"},
        method="GET",
    )
    try:
        with urlopen(request, timeout=8) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise BinanceAccountUnavailable(_exchange_http_error(exc)) from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise BinanceAccountUnavailable("Falha de conexão ou resposta inválida da Binance.") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("balances"), list):
        raise BinanceAccountUnavailable("Resposta da conta Binance em formato inválido.")
    balances = []
    for row in payload["balances"]:
        try:
            free = float(row.get("free", 0))
            locked = float(row.get("locked", 0))
            asset = str(row.get("asset", ""))
        except (TypeError, ValueError):
            continue
        if asset and (free != 0 or locked != 0):
            balances.append({"asset": asset, "free": free, "locked": locked, "total": free + locked})
    return {
        "exchange": "Binance Spot",
        "mode": "read_only",
        "can_trade_flag_reported_by_exchange": bool(payload.get("canTrade", False)),
        "account_type": payload.get("accountType"),
        "update_time": payload.get("updateTime"),
        "balances": balances,
        "balance_count": len(balances),
        "limitations": [
            "Consulta somente leitura; a Central não contém rota para enviar ordens Spot.",
            "Ative somente permissão de leitura na chave API; mantenha trading e saques desativados.",
            "Saldos não incluem avaliação consolidada em moeda de cotação nem posições de margem/futuros.",
        ],
    }
