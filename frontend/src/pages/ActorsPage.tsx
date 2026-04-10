import { useEffect, useState } from "react";

import { getJson, type ActorProfile } from "../lib/api";

export function ActorsPage() {
  const [profiles, setProfiles] = useState<ActorProfile[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getJson<ActorProfile[]>("/api/v1/actors")
      .then(setProfiles)
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <section>
      <div className="page-header">
        <div>
          <p className="eyebrow">Entities</p>
          <h2>Actor Profiles</h2>
        </div>
      </div>

      <div className="source-grid">
        {profiles.map((profile) => (
          <article className="card" key={profile.id}>
            <p className="pill">{profile.primary_type}</p>
            <h3>{profile.primary_value}</h3>
            <p className="meta-row">
              Seen in {profile.finding_count} finding(s)
            </p>
            <p className="meta-row">
              Latest seen: {new Date(profile.latest_seen_at).toLocaleString()}
            </p>
            <div className="observable-list">
              <p className="meta-label">Artifacts</p>
              {profile.artifacts.map((artifact) => (
                <div className="observable-row" key={`${artifact.type}:${artifact.value}`}>
                  <span>{artifact.type}</span>
                  <strong>{artifact.value}</strong>
                </div>
              ))}
            </div>
            <p className="meta-row">
              Finding IDs: {profile.finding_ids.join(", ")}
            </p>
          </article>
        ))}
        {!profiles.length && !error ? (
          <p className="empty-state">No actor profiles derived yet.</p>
        ) : null}
      </div>

      {error ? <p className="feedback error">{error}</p> : null}
    </section>
  );
}
