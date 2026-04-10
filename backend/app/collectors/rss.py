from datetime import datetime, timezone
from typing import Any

import feedparser

from app.collectors.base import BaseCollector


class RSSCollector(BaseCollector):
    name = "rss_feed"
    mode = "rss"

    def __init__(self, url: str) -> None:
        self.url = url

    def fetch(self) -> Any:
        return feedparser.parse(self.url)

    def parse(self, payload: Any) -> list[dict[str, Any]]:
        records: list[dict[str, Any]] = []
        for entry in payload.entries:
            records.append(
                {
                    "title": entry.get("title", "untitled entry"),
                    "summary": entry.get("summary", ""),
                    "url": entry.get("link", ""),
                    "seen_at": datetime.now(timezone.utc),
                }
            )
        return records

    def normalize(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return records

    def dedup(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        seen: set[str] = set()
        deduped: list[dict[str, Any]] = []
        for record in records:
            key = record["title"] + record["url"]
            if key in seen:
                continue
            seen.add(key)
            deduped.append(record)
        return deduped

