"""Canlı kampanya, hatalı bilet (error fare) ve seyahat hackleri RSS radarı."""

from __future__ import annotations

import re
from typing import Any

import feedparser
import httpx

from ucuzakac.data.travel_hacks import DEAL_SOURCES, TRAVEL_HACKS

RSS_FEEDS: list[dict[str, str]] = [
    {
        "id": "ucuzaucak",
        "name": "Ucuza Uçak (TR)",
        "url": "https://ucuzaucak.net/feed/",
        "region": "TR",
        "tag": "kampanya-tr",
    },
    {
        "id": "traveldealz",
        "name": "Travel-Dealz (Global/EU)",
        "url": "https://travel-dealz.com/feed/",
        "region": "GLOBAL",
        "tag": "error-fare",
    },
    {
        "id": "secretflying",
        "name": "Secret Flying",
        "url": "https://www.secretflying.com/blog/feed/",
        "region": "GLOBAL",
        "tag": "error-fare",
    },
]

_HTML_TAG_RE = re.compile(r"<[^>]+>")


def _clean_html(text: str, max_len: int = 220) -> str:
    cleaned = _HTML_TAG_RE.sub(" ", text or "")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > max_len:
        return cleaned[: max_len - 1].rstrip() + "…"
    return cleaned


def fetch_live_deals(
    query: str = "",
    region: str = "all",
    limit: int = 20,
) -> dict[str, Any]:
    """Türkiye ve global kampanya / error fare RSS akışlarından canlı fırsatları çeker."""
    items: list[dict[str, Any]] = []
    errors: list[str] = []
    q = query.lower().strip()

    headers = {"User-Agent": "UcuzaKac/1.0 (+https://github.com/Hanzademir/EnUygunUcus)"}
    for feed_meta in RSS_FEEDS:
        if region == "tr" and feed_meta["region"] != "TR":
            continue
        if region == "global" and feed_meta["region"] != "GLOBAL":
            continue
        try:
            resp = httpx.get(feed_meta["url"], headers=headers, timeout=8.0, follow_redirects=True)
            if resp.status_code != 200:
                errors.append(f"{feed_meta['name']}: HTTP {resp.status_code}")
                continue
            parsed = feedparser.parse(resp.text)
            for entry in parsed.entries[:18]:
                title = (entry.get("title") or "").strip()
                summary = _clean_html(entry.get("summary") or entry.get("description") or "")
                link = entry.get("link") or ""
                published = entry.get("published") or entry.get("updated") or ""
                haystack = f"{title} {summary}".lower()
                if q and q not in haystack:
                    continue
                items.append(
                    {
                        "source": feed_meta["name"],
                        "source_id": feed_meta["id"],
                        "tag": feed_meta["tag"],
                        "region": feed_meta["region"],
                        "title": title,
                        "summary": summary,
                        "link": link,
                        "published": published,
                    }
                )
        except Exception as exc:
            errors.append(f"{feed_meta['name']}: {exc}")

    # TR kaynaklarını öne al, sonra tarihe/sıraya göre kırp
    items.sort(key=lambda x: (0 if x["region"] == "TR" else 1))
    return {
        "count": min(len(items), limit),
        "deals": items[:limit],
        "campaign_hubs": DEAL_SOURCES,
        "hacks": TRAVEL_HACKS,
        "errors": errors,
    }
