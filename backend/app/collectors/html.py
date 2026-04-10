from datetime import datetime, timezone

import httpx
from bs4 import BeautifulSoup

from app.collectors.base import BaseCollector


class HTMLMetadataCollector(BaseCollector):
    name = "html_metadata"
    mode = "html"

    def __init__(self, url: str) -> None:
        self.url = url

    def fetch(self) -> str:
        response = httpx.get(self.url, timeout=15.0)
        response.raise_for_status()
        return response.text

    def parse(self, payload: str) -> list[dict[str, str]]:
        soup = BeautifulSoup(payload, "lxml")
        title = soup.title.string.strip() if soup.title and soup.title.string else self.url
        text = soup.get_text(" ", strip=True)[:3000]
        return [
            {
                "title": title,
                "summary": text,
                "url": self.url,
                "seen_at": datetime.now(timezone.utc).isoformat(),
            }
        ]

    def normalize(self, records: list[dict[str, str]]) -> list[dict[str, str]]:
        return records

    def dedup(self, records: list[dict[str, str]]) -> list[dict[str, str]]:
        return records[:1]

