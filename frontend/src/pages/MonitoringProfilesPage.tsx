import { type FormEvent, useEffect, useState } from "react";

import { getJson, patchJson, postJson, type MonitoringProfile } from "../lib/api";

export function MonitoringProfilesPage() {
  const [profiles, setProfiles] = useState<MonitoringProfile[]>([]);
  const [name, setName] = useState("");
  const [artifactType, setArtifactType] = useState("keyword");
  const [pattern, setPattern] = useState("");
  const [cadenceMinutes, setCadenceMinutes] = useState("60");
  const [notes, setNotes] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busyProfileId, setBusyProfileId] = useState<string | null>(null);

  async function loadProfiles() {
    try {
      setProfiles(await getJson<MonitoringProfile[]>("/api/v1/monitoring-profiles"));
    } catch (err) {
      setError((err as Error).message);
    }
  }

  useEffect(() => {
    loadProfiles();
  }, []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      await postJson<
        MonitoringProfile,
        {
          name: string;
          artifact_type: string;
          pattern: string;
          cadence_minutes: number;
          notes: string;
          enabled: boolean;
        }
      >("/api/v1/monitoring-profiles", {
        name,
        artifact_type: artifactType,
        pattern,
        cadence_minutes: Number(cadenceMinutes),
        notes,
        enabled: true,
      });
      setName("");
      setPattern("");
      setCadenceMinutes("60");
      setNotes("");
      await loadProfiles();
    } catch (err) {
      setError((err as Error).message);
    }
  }

  async function toggleProfile(profile: MonitoringProfile) {
    setError(null);
    setBusyProfileId(profile.id);
    try {
      await patchJson<
        MonitoringProfile,
        { enabled: boolean; cadence_minutes: number; notes: string }
      >(`/api/v1/monitoring-profiles/${profile.id}`, {
        enabled: !profile.enabled,
        cadence_minutes: profile.cadence_minutes,
        notes: profile.notes,
      });
      await loadProfiles();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusyProfileId(null);
    }
  }

  return (
    <section>
      <div className="page-header">
        <div>
          <p className="eyebrow">Profiles</p>
          <h2>Monitoring Profiles</h2>
        </div>
      </div>

      <div className="split-layout">
        <form className="card form-stack" onSubmit={submit}>
          <h3>Create monitoring profile</h3>
          <input
            value={name}
            onChange={(event) => setName(event.target.value)}
            placeholder="Brand monitoring"
          />
          <select value={artifactType} onChange={(event) => setArtifactType(event.target.value)}>
            <option value="keyword">Keyword</option>
            <option value="domain">Domain</option>
            <option value="email">Email</option>
            <option value="telegram">Telegram</option>
            <option value="bitcoin_wallet">Bitcoin wallet</option>
            <option value="pgp_fingerprint">PGP fingerprint</option>
            <option value="onion">Onion</option>
          </select>
          <input
            value={pattern}
            onChange={(event) => setPattern(event.target.value)}
            placeholder="example.com or actor handle"
          />
          <input
            min={5}
            type="number"
            value={cadenceMinutes}
            onChange={(event) => setCadenceMinutes(event.target.value)}
            placeholder="Cadence minutes"
          />
          <textarea
            value={notes}
            onChange={(event) => setNotes(event.target.value)}
            rows={4}
            placeholder="Why this profile matters"
          />
          <button type="submit" disabled={!name.trim() || !pattern.trim()}>
            Save monitoring profile
          </button>
          <p className="meta-row">
            Profiles define what users want to track over time and automatically seed the watchlist for correlation.
          </p>
        </form>

        <div className="card">
          <h3>Saved profiles</h3>
          <div className="compact-list">
            {profiles.map((profile) => (
              <div className="compact-row" key={profile.id}>
                <span className="pill">{profile.artifact_type}</span>
                <div>
                  <strong>{profile.pattern}</strong>
                  <p className="meta-row">{profile.name}</p>
                  <p className="meta-row">
                    cadence: every {profile.cadence_minutes} minute(s)
                  </p>
                  {profile.notes ? <p className="meta-row">{profile.notes}</p> : null}
                </div>
                <button
                  className="toolbar-button"
                  disabled={busyProfileId === profile.id}
                  onClick={() => toggleProfile(profile)}
                  type="button"
                >
                  {profile.enabled ? "Disable" : "Enable"}
                </button>
              </div>
            ))}
            {!profiles.length ? <p className="empty-state">No monitoring profiles yet.</p> : null}
          </div>
        </div>
      </div>

      {error ? <p className="feedback error">{error}</p> : null}
    </section>
  );
}
