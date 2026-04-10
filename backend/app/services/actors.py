from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.finding import FindingModel
from app.schemas.actor_profile import ActorArtifact, ActorProfile


class ActorProfileService:
    ACTOR_TYPES = {"onion", "telegram", "bitcoin_wallet", "pgp_fingerprint"}

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_profiles(self) -> list[ActorProfile]:
        findings = self.db.scalars(select(FindingModel)).all()
        groups: dict[tuple[str, str], dict[str, object]] = {}

        for finding in findings:
            actor_observables = [
                item for item in finding.observables if item.get("type") in self.ACTOR_TYPES
            ]
            if not actor_observables:
                continue

            primary = actor_observables[0]
            key = (str(primary.get("type")), str(primary.get("value")).lower())
            if key not in groups:
                groups[key] = {
                    "primary_type": str(primary.get("type")),
                    "primary_value": str(primary.get("value")),
                    "artifacts": set(),
                    "finding_ids": [],
                    "latest_seen_at": finding.first_seen_at,
                }

            group = groups[key]
            group["finding_ids"].append(finding.id)
            if finding.first_seen_at > group["latest_seen_at"]:
                group["latest_seen_at"] = finding.first_seen_at

            artifact_set = group["artifacts"]
            for observable in actor_observables:
                artifact_set.add((str(observable.get("type")), str(observable.get("value"))))

        profiles: list[ActorProfile] = []
        for primary_key, group in groups.items():
            artifact_values = sorted(group["artifacts"], key=lambda item: (item[0], item[1]))
            finding_ids = sorted(set(group["finding_ids"]))
            profiles.append(
                ActorProfile(
                    id=f"act_{primary_key[0]}_{primary_key[1]}",
                    primary_type=str(group["primary_type"]),
                    primary_value=str(group["primary_value"]),
                    artifacts=[
                        ActorArtifact(type=artifact_type, value=artifact_value)
                        for artifact_type, artifact_value in artifact_values
                    ],
                    finding_count=len(finding_ids),
                    finding_ids=finding_ids,
                    latest_seen_at=group["latest_seen_at"],
                )
            )

        profiles.sort(key=lambda item: (item.finding_count, item.latest_seen_at), reverse=True)
        return profiles
