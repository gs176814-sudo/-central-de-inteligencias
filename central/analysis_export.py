"""Reliable append-only mirror for graphical market analyses in the external Obsidian map.

The operational database remains the source of truth. GitHub is an audit mirror:
a missing token or GitHub outage must never fail or block a market analysis.
"""
from __future__ import annotations

import base64
import json
import os
import time
from datetime import datetime
from zoneinfo import ZoneInfo

import requests

GITHUB_API = "https://api.github.com"
DEFAULT_REPOSITORY = "gs176814-sudo/central-obsidian"
DEFAULT_PATH = "01 - Central de Inteligencias/Registro de Desempenho das Analises Graficas.md"
DEFAULT_BRANCH = "main"


def _local_date(value: str | None) -> str:
    if value:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return parsed.astimezone(ZoneInfo("America/Sao_Paulo")).strftime("%Y-%m-%d %H:%M:%S %Z")
        except (TypeError, ValueError):
            pass
    return datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%Y-%m-%d %H:%M:%S %Z")


def render_analysis_entry(record: dict) -> str:
    """Render a compact, auditable Markdown entry without secrets or mutable outcomes."""
    record_id = str(record.get("id") or "").strip()
    if not record_id:
        raise ValueError("Registro de análise sem ID persistente.")
    context = record.get("market_context") if isinstance(record.get("market_context"), dict) else {}
    indicators = context.get("indicators") if isinstance(context.get("indicators"), dict) else {}
    levels = context.get("levels") if isinstance(context.get("levels"), dict) else {}
    decision = record.get("decision_status") or "não_classificada"
    decision_detail = record.get("decision") if isinstance(record.get("decision"), dict) else {}
    direction = decision_detail.get("direction") or "não informado"
    source = record.get("market_data_source") or record.get("source") or "não informado"
    lines = [
        f"<!-- central-forecast:{record_id} -->",
        f"### {_local_date(record.get('created_at') or record.get('observed_at'))} — {record.get('symbol', 'ativo não informado')} / {record.get('interval', 'timeframe não informado')}",
        "",
        f"- **ID:** `{record_id}`",
        f"- **Fonte/venue:** {source}",
        f"- **Decisão:** {decision}",
        f"- **Direção técnica:** {direction}",
        f"- **Preço de referência:** {record.get('reference_price', 'não informado')}",
        f"- **Último candle fechado:** {record.get('last_candle_close_time', 'não informado')}",
        "- **Indicadores registrados:**",
    ]
    indicator_labels = {
        "sma20": "SMA20", "sma50": "SMA50", "rsi14": "RSI14",
        "atr14": "ATR14", "volume_vs_avg20": "Volume relativo (média 20)",
        "average_volume20": "Volume médio 20", "volume_sma5_vs_avg20": "Volume SMA5 / média20",
        "taker_buy_ratio_20": "Taker-buy ratio 20",
    }
    found = False
    for key, label in indicator_labels.items():
        if indicators.get(key) is not None:
            lines.append(f"  - {label}: {indicators[key]}")
            found = True
    if not found:
        lines.append("  - Não informado pelo snapshot.")
    for key, label in (
        ("support_zones", "Zonas de suporte"), ("resistance_zones", "Zonas de resistência"),
        ("support", "Suporte"), ("resistance", "Resistência"),
    ):
        value = levels.get(key)
        if value is not None:
            lines.append(f"- **{label}:** {json.dumps(value, ensure_ascii=False, separators=(',', ':'))[:1200]}")
    liquidity = context.get("liquidity") if isinstance(context.get("liquidity"), dict) else {}
    if liquidity:
        for key, label in (
            ("spread_bps", "Spread (bps)"), ("depth_1pct", "Profundidade 1%"),
            ("imbalance", "Desequilíbrio do livro"), ("observed_at", "Livro observado em"),
            ("reference_time_gap_seconds", "Defasagem candle/livro (s)"),
        ):
            if liquidity.get(key) is not None:
                lines.append(f"- **{label}:** {liquidity[key]}")
    rationale = str(decision_detail.get("reason") or "")[:1200].strip()
    if rationale:
        lines.extend(["", "**Justificativa consolidada**", "", rationale])
    roles = record.get("roles") if isinstance(record.get("roles"), list) else []
    if roles:
        lines.extend(["", "**Evidências dos agentes**", ""])
        for role in roles[:6]:
            if isinstance(role, dict) and role.get("finding"):
                lines.append(f"- **{str(role.get('agent') or 'Agente')[:100]}:** {str(role['finding'])[:450]}")
    limitations = record.get("limitations") or context.get("limitations") or []
    if limitations:
        lines.extend(["", "**Limitações da coleta**", ""])
        lines.extend(f"- {str(item)[:300]}" for item in limitations[:12])
    lines.extend([
        "", "_Snapshot inicial imutável; avaliações posteriores devem ser anexadas ao registro no banco, sem reescrever esta evidência._",
        "",
    ])
    return "\n".join(lines)


def render_evaluation_entry(event: dict) -> str:
    """Render an evaluation revision as a new entry linked to its immutable forecast."""
    forecast = event.get("forecast") if isinstance(event.get("forecast"), dict) else {}
    forecast_id = str(forecast.get("id") or "")
    event_id = str(event.get("event_id") or "")
    if not forecast_id or not event_id:
        raise ValueError("Evento de avaliação sem identificadores.")
    evaluation = forecast.get("evaluation") if isinstance(forecast.get("evaluation"), dict) else {}
    lines = [
        f"<!-- central-forecast-evaluation:{event_id} -->",
        f"#### Atualização de desempenho — {forecast.get('symbol', 'ativo')} / {forecast.get('interval', 'timeframe')}",
        "",
        f"- **ID da análise original:** `{forecast_id}`",
        f"- **Avaliado em:** {_local_date(forecast.get('updated_at'))}",
        f"- **Status geral:** {forecast.get('evaluation_status', 'não informado')}",
    ]
    for horizon, result in evaluation.items():
        if not isinstance(result, dict):
            continue
        lines.append(
            f"- **{horizon}:** status={result.get('status', 'não informado')}; "
            f"preço observado={result.get('observed_price')}; retorno={result.get('return_pct')}%; "
            f"avaliado em={result.get('evaluated_at')}"
        )
    lines.extend(["", "_Atualização append-only: não altera o snapshot original da análise._", ""])
    return "\n".join(lines)


def append_analysis_to_github(record: dict, token: str | None = None) -> dict:
    """Append one idempotent entry to the configured GitHub Markdown file."""
    token = (token or os.getenv("CENTRAL_ANALYSIS_LOG_GITHUB_TOKEN", "")).strip()
    if not token:
        return {"status": "blocked_missing_token", "detail": "GitHub token not configured"}
    repository = os.getenv("CENTRAL_ANALYSIS_LOG_GITHUB_REPOSITORY", DEFAULT_REPOSITORY).strip()
    path = os.getenv("CENTRAL_ANALYSIS_LOG_GITHUB_PATH", DEFAULT_PATH).strip()
    branch = os.getenv("CENTRAL_ANALYSIS_LOG_GITHUB_BRANCH", DEFAULT_BRANCH).strip()
    if not repository or not path or not branch:
        return {"status": "blocked_invalid_config", "detail": "GitHub repository/path/branch missing"}
    url = f"{GITHUB_API}/repos/{repository}/contents/{requests.utils.quote(path, safe='/')}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    is_evaluation = record.get("event_type") == "evaluation_update"
    forecast = record.get("forecast") if is_evaluation and isinstance(record.get("forecast"), dict) else record
    entry = render_evaluation_entry(record) if is_evaluation else render_analysis_entry(forecast)
    marker = (
        f"<!-- central-forecast-evaluation:{record['event_id']} -->"
        if is_evaluation else f"<!-- central-forecast:{record['id']} -->"
    )
    for attempt in range(3):
        response = requests.get(url, headers=headers, params={"ref": branch}, timeout=12)
        if response.status_code != 200:
            return {"status": "retry", "detail": f"GitHub read HTTP {response.status_code}"}
        current = response.json()
        try:
            existing = base64.b64decode(current["content"]).decode("utf-8")
            sha = current["sha"]
        except (KeyError, ValueError, TypeError):
            return {"status": "retry", "detail": "GitHub returned an invalid Markdown file payload"}
        if marker in existing:
            return {"status": "exported", "commit_sha": None, "already_present": True}
        date_value = (
            forecast.get("updated_at") or forecast.get("created_at")
            if is_evaluation else forecast.get("created_at") or forecast.get("observed_at")
        )
        date_key = _local_date(date_value)[:10]
        date_marker = f"<!-- central-date:{date_key} -->"
        if date_marker not in existing:
            entry = f"{date_marker}\n## {date_key}\n\n{entry}"
        updated = existing.rstrip() + "\n\n" + entry
        payload = {
            "message": f"Registro gráfico automático: {forecast.get('symbol', 'ativo')} {forecast.get('interval', '')}".strip()[:120],
            "content": base64.b64encode(updated.encode("utf-8")).decode("ascii"),
            "sha": sha,
            "branch": branch,
        }
        response = requests.put(url, headers=headers, json=payload, timeout=12)
        if response.status_code in (200, 201):
            result = response.json()
            return {"status": "exported", "commit_sha": (result.get("commit") or {}).get("sha")}
        if response.status_code == 409 and attempt < 2:
            time.sleep(0.25 * (attempt + 1))
            continue
        return {"status": "retry", "detail": f"GitHub write HTTP {response.status_code}"}
    return {"status": "retry", "detail": "GitHub file changed concurrently; retry later"}
