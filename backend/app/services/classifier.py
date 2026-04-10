import re

from app.services.osint import OSINTExtractor


class FindingClassifier:
    def __init__(self) -> None:
        self.extractor = OSINTExtractor()

    def classify(
        self, content: str
    ) -> tuple[str, str, float, str, list[dict[str, str]], str]:
        observables = self.extractor.extract(content)
        email = self._first(observables, "email")
        onion = self._first(observables, "onion")
        wallet = self._first(observables, "bitcoin_wallet")
        telegram = self._first(observables, "telegram")
        pgp = self._first(observables, "pgp_fingerprint")
        url = self._first(observables, "url")
        ipv4 = self._first(observables, "ipv4")
        domain = self._first(observables, "domain")

        if email:
            return (
                "credential_leak",
                "high",
                0.9,
                "Force password reset, verify MFA, and revoke active sessions.",
                observables,
                email,
            )
        if onion:
            return (
                "darkweb_reference",
                "high",
                0.82,
                "Capture the reference, preserve evidence, and correlate with known infrastructure or extortion activity.",
                observables,
                onion,
            )
        if wallet or telegram or pgp:
            return (
                "threat_actor_artifact",
                "medium",
                0.72,
                "Correlate the actor artifact with other sightings and link it to existing cases, IOCs, or personas.",
                observables,
                wallet or telegram or pgp or "unassigned",
            )
        if url or ipv4:
            return (
                "infrastructure_mention",
                "medium",
                0.68,
                "Validate the infrastructure reference, enrich it with reputation context, and check internal exposure.",
                observables,
                url or ipv4 or "unassigned",
            )
        if domain:
            return (
                "brand_mention",
                "medium",
                0.65,
                "Validate context, capture evidence, and correlate with other sightings.",
                observables,
                domain,
            )
        return (
            "generic_chatter",
            "low",
            0.35,
            "Retain for analyst review and suppress if non-actionable.",
            observables,
            "unassigned",
        )

    def _first(self, observables: list[dict[str, str]], observable_type: str) -> str | None:
        item = next((observable for observable in observables if observable["type"] == observable_type), None)
        return item["value"] if item else None
