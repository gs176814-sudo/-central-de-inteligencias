"""Official Brazilian macro context from Banco Central do Brasil SGS public data."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import math
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs"


class MacroDataError(RuntimeError):
    pass


SERIES = {
    "selic_meta": {"code": 432, "name": "Meta Selic definida pelo Copom", "unit": "% ao ano", "frequency": "diária"},
    "usd_brl": {"code": 1, "name": "Dólar americano — taxa de venda", "unit": "BRL por USD", "frequency": "diária"},
    "ibc_br": {"code": 24363, "name": "Índice de Atividade Econômica do Banco Central (IBC-Br)", "unit": "índice", "frequency": "mensal"},
}


def fetch_sgs_series(code: int, limit: int = 5) -> list[dict]:
    if code not in {432, 1, 24363} or limit < 2 or limit > 20:
        raise ValueError("Série ou quantidade inválida.")
    url = f"{BASE_URL}.{code}/dados/ultimos/{limit}?formato=json"
    request = Request(url, headers={"User-Agent": "CentralDeInteligencias/0.1"})
    try:
        with urlopen(request, timeout=8) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, OSError, ValueError) as exc:
        raise MacroDataError(f"Falha ao consultar a série SGS {code}.") from exc
    if not isinstance(payload, list) or not payload:
        raise MacroDataError(f"A série SGS {code} não retornou observações.")
    result = []
    try:
        today = datetime.now(ZoneInfo("America/Sao_Paulo")).date()
        previous_date = None
        for row in payload:
            value = float(row["valor"])
            date = str(row["data"])
            parsed_date = datetime.strptime(date, "%d/%m/%Y").date()
            if not math.isfinite(value):
                raise ValueError("Valor não finito.")
            if parsed_date > today:
                raise ValueError("A série SGS contém observação futura em relação à data de consulta.")
            if previous_date is not None and parsed_date <= previous_date:
                raise ValueError("A série SGS não está em ordem cronológica estrita.")
            previous_date = parsed_date
            result.append({"date": date, "value": value})
    except ValueError as exc:
        detail = str(exc)
        if "observação futura" in detail.lower():
            raise MacroDataError(
                f"A série SGS {code} retornou observação futura; o dado foi rejeitado por integridade temporal."
            ) from exc
        if "ordem cronológica" in detail.lower():
            raise MacroDataError(
                f"A série SGS {code} retornou observações fora de ordem cronológica; os dados foram rejeitados."
            ) from exc
        raise MacroDataError(f"Formato inválido na série SGS {code}.") from exc
    except (KeyError, TypeError) as exc:
        raise MacroDataError(f"Formato inválido na série SGS {code}.") from exc
    return result


def fetch_brazil_macro_snapshot() -> dict:
    observed_at = datetime.now(timezone.utc).isoformat()
    indicators = {}
    errors = {}
    for key, metadata in SERIES.items():
        try:
            values = fetch_sgs_series(metadata["code"])
            latest = values[-1]
            previous = values[-2] if len(values) > 1 else None
            latest_date = datetime.strptime(latest["date"], "%d/%m/%Y").date()
            today = datetime.now(ZoneInfo("America/Sao_Paulo")).date()
            data_age_days = (today - latest_date).days
            freshness_limit_days = 7 if metadata["frequency"] == "diária" else 90
            indicators[key] = {
                **metadata,
                "data_age_days": data_age_days,
                "freshness_limit_days": freshness_limit_days,
                "freshness": "fresh" if data_age_days <= freshness_limit_days else "stale",
                "latest": latest,
                "previous": previous,
                "change": round(latest["value"] - previous["value"], 6) if previous else None,
                "observations": values,
                "status": "available",
            }
        except (MacroDataError, ValueError) as exc:
            errors[key] = str(exc)
            indicators[key] = {**metadata, "status": "unavailable", "error": str(exc)}
    return {
        "region": "Brasil",
        "source": "Banco Central do Brasil — Sistema Gerenciador de Séries Temporais (SGS)",
        "source_url": "https://dadosabertos.bcb.gov.br/",
        "observed_at": observed_at,
        "indicators": indicators,
        "errors": errors,
        "limitations": [
            "As séries têm periodicidade diária ou mensal conforme o indicador; não representam cotações intradiárias.",
            "A meta Selic é decisão de política monetária, não previsão de direção de ativos.",
            "A cotação do dólar é referência oficial diária e pode diferir do preço negociado agora.",
            "Séries quantitativas cobrem o Brasil (Selic, câmbio e IBC-Br); Fed/BCE são acompanhados por comunicados e calendário, não por séries quantitativas nesta versão.",
        ],
    }
