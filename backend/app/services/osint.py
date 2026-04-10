import re


class OSINTExtractor:
    PATTERNS: list[tuple[str, str]] = [
        ("email", r"[\w.+-]+@[\w.-]+\.\w+"),
        ("url", r"https?://[^\s|]+"),
        ("onion", r"\b[a-z2-7]{56}\.onion\b"),
        ("telegram", r"(?:https?://t\.me/|@)([A-Za-z0-9_]{5,32})"),
        ("bitcoin_wallet", r"\b(?:bc1[a-z0-9]{25,87}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})\b"),
        ("pgp_fingerprint", r"\b(?:[A-Fa-f0-9]{4}\s){9}[A-Fa-f0-9]{4}\b|\b[A-Fa-f0-9]{40}\b"),
        ("ipv4", r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
        ("domain", r"\b(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}\b"),
    ]

    def extract(self, content: str) -> list[dict[str, str]]:
        observables: list[dict[str, str]] = []
        seen: set[tuple[str, str]] = set()

        for observable_type, pattern in self.PATTERNS:
            for match in re.finditer(pattern, content):
                value = match.group(1) if observable_type == "telegram" and match.lastindex else match.group(0)
                normalized = value.strip()
                key = (observable_type, normalized.lower())
                if key in seen:
                    continue
                seen.add(key)
                observables.append({"type": observable_type, "value": normalized})

        return observables
