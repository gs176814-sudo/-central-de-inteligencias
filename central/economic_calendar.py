"""Official macroeconomic calendar: BCB Copom, Federal Reserve and BLS.

BCB/Fed policy dates are maintained from their official published schedules.
BLS release events are fetched from the official, automatically updated ICS feed.
Impact labels are transparent Central heuristics, not labels supplied by sources.
"""
from __future__ import annotations

import re
from datetime import date, datetime, time, timedelta, timezone
from html import unescape
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

BLS_ICS_URL = "https://www.bls.gov/schedule/news_release/bls.ics"
BLS_PAGE_URL = "https://www.bls.gov/schedule/news_release/"
BCB_URL = "https://www.bcb.gov.br/controleinflacao/Copom"
BCB_SCHEDULE_URL = "https://www.bcb.gov.br/estabilidadefinanceira/exibenormativo?tipo=Comunicado&numero=45452"
FED_URL = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
MAX_ICS_BYTES = 3_000_000


class CalendarDataError(RuntimeError):
    """Raised when an official calendar cannot be parsed safely."""


def _unescape_ics(value: str) -> str:
    return (value.replace(r"\n", "\n").replace(r"\,", ",")
            .replace(r"\;", ";").replace(r"\\", "\\"))

def _unfold_ics(text: str) -> list[str]:
    lines: list[str] = []
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.startswith((" ", "\t")) and lines:
            lines[-1] += line[1:]
        else:
            lines.append(line)
    return lines


def _parse_ics_datetime(value: str, params: dict[str, str]) -> tuple[datetime, bool]:
    value = value.strip()
    if params.get("VALUE", "").upper() == "DATE" or re.fullmatch(r"\d{8}", value):
        parsed = datetime.strptime(value, "%Y%m%d").replace(tzinfo=ZoneInfo("America/New_York"))
        return parsed, True
    if value.endswith("Z"):
        return datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc), False
    parsed = datetime.strptime(value, "%Y%m%dT%H%M%S")
    tz_name = params.get("TZID", "America/New_York")
    try:
        return parsed.replace(tzinfo=ZoneInfo(tz_name)), False
    except ZoneInfoNotFoundError as exc:
        raise CalendarDataError("Fuso horário desconhecido no calendário oficial.") from exc


def parse_ics_calendar(payload: bytes, source: str = "Bureau of Labor Statistics",
                       source_url: str = BLS_ICS_URL) -> list[dict]:
    if not isinstance(payload, bytes) or len(payload) > MAX_ICS_BYTES:
        raise CalendarDataError("Calendário ICS excede o limite permitido.")
    try:
        text = payload.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise CalendarDataError("Codificação inválida no calendário ICS.") from exc
    events: list[dict] = []
    current: dict[str, tuple[dict[str, str], str]] | None = None
    for line in _unfold_ics(text):
        if line == "BEGIN:VEVENT":
            current = {}
            continue
        if line == "END:VEVENT":
            if current is None:
                continue
            raw_start = current.get("DTSTART")
            raw_summary = current.get("SUMMARY")
            if raw_start and raw_summary:
                start, all_day = _parse_ics_datetime(raw_start[1], raw_start[0])
                summary = _unescape_ics(raw_summary[1]).strip()
                if summary:
                    raw_url = current.get("URL")
                    link = _unescape_ics(raw_url[1]).strip() if raw_url else source_url
                    if not link.startswith("https://"):
                        link = source_url
                    events.append({
                        "id": _unescape_ics(current.get("UID", ({}, summary))[1]),
                        "source": source,
                        "title": summary[:240],
                        "starts_at": start.astimezone(timezone.utc).isoformat(),
                        "source_timezone": str(start.tzinfo),
                        "all_day": all_day,
                        "impact": classify_bls_impact(summary),
                        "impact_basis": "Regra heurística da Central por tema do indicador; não fornecida pelo BLS.",
                        "url": link,
                        "source_url": source_url,
                    })
            current = None
            continue
        if current is None or ":" not in line:
            continue
        left, value = line.split(":", 1)
        parts = left.split(";")
        key = parts[0].upper()
        params = {}
        for part in parts[1:]:
            if "=" in part:
                name, val = part.split("=", 1)
                params[name.upper()] = val.strip('"')
        current[key] = (params, value)
    return events


def classify_bls_impact(title: str) -> str:
    """Transparent topic heuristic; never presented as an official source rating."""
    text = title.casefold()
    high = ("consumer price index", "employment situation", "producer price index",
            "job openings and labor turnover", "employment cost index")
    medium = ("productivity", "import and export price", "real earnings",
              "import/export", "labor force")
    if any(term in text for term in high):
        return "high"
    if any(term in text for term in medium):
        return "medium"
    return "low"


def _policy_event(source: str, title: str, local_dt: datetime, zone: str,
                  url: str, event_id: str, impact: str = "high",
                  note: str = "", all_day: bool = False) -> dict:
    aware = local_dt.replace(tzinfo=ZoneInfo(zone))
    return {
        "id": event_id,
        "source": source,
        "title": title,
        "starts_at": aware.astimezone(timezone.utc).isoformat(),
        "source_timezone": zone,
        "all_day": all_day,
        "impact": impact,
        "impact_basis": "Classificação editorial da Central para evento de política monetária.",
        "url": url,
        "source_url": url,
        "note": note,
    }


def official_policy_events() -> list[dict]:
    """Return scheduled 2027 policy events from official BCB and Fed releases."""
    events: list[dict] = []
    bcb_meetings = [
        (1, 26, 27), (3, 16, 17), (4, 27, 28), (6, 15, 16),
        (8, 3, 4), (9, 21, 22), (10, 26, 27), (12, 7, 8),
    ]
    for month, first, second in bcb_meetings:
        tag = f"bcb-copom-2027-{month:02d}"
        events.append(_policy_event(
            "Banco Central do Brasil", "Reunião do Copom (início)", datetime(2027, month, first, 0, 0),
            "America/Sao_Paulo", BCB_URL, tag + "-meeting", note="Agenda oficial; reunião em dois dias.", all_day=True
        ))
        events.append(_policy_event(
            "Banco Central do Brasil", "Decisão do Copom (horário previsto)", datetime(2027, month, second, 18, 30),
            "America/Sao_Paulo", BCB_SCHEDULE_URL, tag + "-decision",
            note="O BCB informa divulgação no dia da segunda sessão, a partir de 18h30 BRT."
        ))

    fed_meetings = [
        (1, 26, 27), (3, 16, 17), (4, 27, 28), (6, 8, 9),
        (7, 27, 28), (9, 14, 15), (10, 26, 27), (11, 16, 17),
    ]
    for month, first, second in fed_meetings:
        tag = f"fed-fomc-2027-{month:02d}"
        events.append(_policy_event(
            "Federal Reserve", "Reunião do FOMC (início)", datetime(2027, month, first, 0, 0),
            "America/New_York", FED_URL, tag + "-meeting",
            note="Agenda oficial provisória; datas podem ser revistas.", all_day=True
        ))
        if month == 10:
            events.append(_policy_event(
                "Federal Reserve", "Reunião de estratégia de política monetária do FOMC",
                datetime(2027, month, first, 0, 0), "America/New_York",
                FED_URL, tag + "-strategy",
                note="O Fed informa que esta reunião é dedicada à discussão da estratégia; não há decisão de taxa prevista.",
                all_day=True,
            ))
        else:
            events.append(_policy_event(
                "Federal Reserve", "Decisão de política monetária do FOMC (horário previsto)",
                datetime(2027, month, second, 14, 0), "America/New_York",
                FED_URL, tag + "-decision",
                note="O Fed informa divulgação às 14h ET no segundo dia; agenda sujeita a revisão."
            ))
    return events


def fetch_bls_events() -> dict:
    request = Request(BLS_ICS_URL, headers={
        "User-Agent": "CentralDeInteligencias/0.1",
        "Accept": "text/calendar, text/plain",
    })
    try:
        with urlopen(request, timeout=10) as response:
            payload = response.read(MAX_ICS_BYTES + 1)
        events = parse_ics_calendar(payload)
        if not events:
            raise CalendarDataError("Feed BLS acessível, mas sem eventos válidos.")
        return {"source": "Bureau of Labor Statistics", "status": "available",
                "events": events, "source_url": BLS_ICS_URL,
                "note": "Feed oficial atualizado pelo BLS; horários no fuso America/New_York."}
    except (HTTPError, URLError, TimeoutError, OSError, CalendarDataError) as exc:
        return {"source": "Bureau of Labor Statistics", "status": "unavailable",
                "events": [], "source_url": BLS_ICS_URL, "error": str(exc)}


def fetch_economic_calendar(days: int = 90, now: datetime | None = None) -> dict:
    if not isinstance(days, int) or days < 1 or days > 365:
        raise ValueError("O horizonte do calendário deve estar entre 1 e 365 dias.")
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        raise ValueError("A data de referência deve conter fuso horário.")
    current = current.astimezone(timezone.utc)
    end = current + timedelta(days=days)
    bcb_events = official_policy_events()
    bls_result = fetch_bls_events()
    events = bcb_events + bls_result["events"]
    events = [event for event in events
              if current <= datetime.fromisoformat(event["starts_at"]) < end]
    events.sort(key=lambda item: item["starts_at"])
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "timezone_display": "America/Sao_Paulo",
        "horizon_days": days,
        "events": events,
        "sources": [
            {"name": "Banco Central do Brasil — Copom", "status": "available",
             "url": BCB_URL, "schedule_url": BCB_SCHEDULE_URL,
             "note": "Agenda oficial de 2027; decisão prevista a partir de 18h30 BRT no segundo dia."},
            {"name": "Federal Reserve — FOMC", "status": "available",
             "url": FED_URL, "note": "Agenda de 2027 publicada como provisória."},
            {"name": bls_result["source"], "status": bls_result["status"],
             "url": bls_result["source_url"], "note": bls_result.get("note", bls_result.get("error", ""))},
        ],
        "limitations": [
            "O calendário cobre Copom, FOMC e divulgações do BLS; não é um calendário econômico mundial completo.",
            "Datas futuras do FOMC são provisórias e podem ser alteradas pela instituição.",
            "Eventos BLS são obtidos do ICS oficial; disponibilidade pode variar.",
            "Impacto é classificação editorial/heurística da Central, não previsão de volatilidade nem rótulo oficial.",
            "Os horários são convertidos para UTC e preservam o fuso de origem para exibição correta.",
        ],
    }
