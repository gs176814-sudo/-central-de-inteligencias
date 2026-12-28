"""Binance Spot account reader using read-only signed endpoints only."""
from __future__ import annotations

import hashlib
import hmac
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
        "note": "Configure uma chave com permissão somente de leitura; não habilite trade ou saque.",
    }


def fetch_spot_account() -> dict[str, Any]:
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    secret = os.getenv("BINANCE_API_SECRET", "").strip()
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
            payload = __import__("json").loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code in {401, 403}:
            raise BinanceAccountUnavailable("Binance recusou a chave. Verifique permissões de leitura e restrições de IP.") from exc
        raise BinanceAccountUnavailable(f"Binance respondeu HTTP {exc.code}.") from exc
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
