"""Primary-source central-bank news reader (RSS/Atom), read-only."""
from __future__ import annotations

import re
from datetime import datetime, timezone
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from html import unescape
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

FEEDS = {
    "Federal Reserve": "https://www.federalreserve.gov/feeds/press_all.xml",
    "Banco Central Europeu": "https://www.ecb.europa.eu/rss/press.html",
    "Banco Central do Brasil — Atas do Copom": "https://www.bcb.gov.br/api/feed/sitebcb/atascopom",
}
MAX_BYTES = 2_000_000


class NewsFeedError(RuntimeError):
    pass


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _child_text(element: ET.Element, *names: str) -> str:
    wanted = set(names)
    for child in list(element):
        if _local_name(child.tag) in wanted:
            if _local_name(child.tag) == "link":
                href = child.attrib.get("href")
                if href:
                    return href.strip()
            return "".join(child.itertext()).strip()
    return ""


def _clean_summary(value: str, max_length: int = 600) -> str:
    value = re.sub(r"<[^>]*>", " ", value or "")
    value = unescape(re.sub(r"\s+", " ", value)).strip()
    return value[:max_length]


def parse_feed(xml_bytes: bytes, source: str, source_url: str, limit: int = 20) -> list[dict]:
    if len(xml_bytes) > MAX_BYTES:
        raise NewsFeedError("Feed excede o limite de tamanho.")
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError as exc:
        raise NewsFeedError("XML do feed inválido.") from exc
    entries = [node for node in root.iter() if _local_name(node.tag) in {"item", "entry"}]
    result = []
    for item in entries[:limit]:
        title = _child_text(item, "title")
        link = _child_text(item, "link")
        if not link:
            for child in list(item):
                if _local_name(child.tag) == "link" and child.attrib.get("href"):
                    link = child.attrib["href"].strip()
                    break
        published = _child_text(item, "pubdate", "published", "updated", "date")
        summary = _child_text(item, "description", "summary", "content", "encoded")
        if title and link.startswith(("https://", "http://")):
            result.append({
                "source": source,
                "title": _clean_summary(title, 300),
                "published_at": published,
                "summary": _clean_summary(summary),
                "url": link,
                "feed_url": source_url,
            })
    return result


def _fetch_one(source: str, url: str) -> dict:
    request = Request(url, headers={
        "User-Agent": "CentralDeInteligencias/0.1 (+https://github.com/gs176814-sudo/-central-de-inteligencias)",
        "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml",
    })
    try:
        with urlopen(request, timeout=8) as response:
            payload = response.read(MAX_BYTES + 1)
        entries = parse_feed(payload, source, url)
        if not entries:
            raise NewsFeedError("Feed acessível, mas sem notícias válidas.")
        return {"source": source, "status": "available", "items": entries, "fetched_at": datetime.now(timezone.utc).isoformat()}
    except (HTTPError, URLError, TimeoutError, OSError, NewsFeedError) as exc:
        return {"source": source, "status": "unavailable", "items": [], "error": str(exc), "fetched_at": datetime.now(timezone.utc).isoformat()}


def fetch_global_central_bank_news() -> dict:
    sources = []
    with ThreadPoolExecutor(max_workers=len(FEEDS)) as executor:
        futures = [executor.submit(_fetch_one, source, url) for source, url in FEEDS.items()]
        for future in as_completed(futures):
            sources.append(future.result())
    items = [item for source in sources for item in source["items"]]
    return {
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "source_type": "RSS/Atom de comunicados oficiais",
        "sources": sources,
        "items": items,
        "available_sources": sum(x["status"] == "available" for x in sources),
        "limitations": [
            "São publicações institucionais primárias do BCB, Fed e BCE; não representam cobertura jornalística ampla nem incluem imprensa comercial.",
            "A publicação de uma notícia não prova impacto causal nem direção de preço.",
            "Datas e conteúdos são fornecidos pelas instituições e podem ter formatos diferentes.",
            "Nenhuma classificação automática de sentimento ou sinal de negociação é inferida.",
        ],
    }
