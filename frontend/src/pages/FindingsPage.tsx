import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";

import {
  getJson,
  patchJson,
  postJson,
  type Finding,
  type FindingDetail,
  type Investigation,
} from "../lib/api";

export function FindingsPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [findings, setFindings] = useState<Finding[]>([]);
  const [investigations, setInvestigations] = useState<Investigation[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [detail, setDetail] = useState<FindingDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState("all");
  const [noteDraft, setNoteDraft] = useState("");
  const [selectedInvestigationId, setSelectedInvestigationId] = useState("");
  const [busy, setBusy] = useState(false);

  async function loadFindings(preferredId?: string | null) {
    try {
      const data = await getJson<Finding[]>("/api/v1/findings");
      setFindings(data);
      if (!data.length) {
        setSelectedId(null);
        return;
      }

      const nextSelectedId =
        preferredId && data.find((finding) => finding.id === preferredId)
          ? preferredId
          : data[0].id;
      setSelectedId(nextSelectedId);
    } catch (err) {
      setError((err as Error).message);
    }
  }

  useEffect(() => {
    loadFindings();
    getJson<Investigation[]>("/api/v1/investigations")
      .then((data) => {
        setInvestigations(data);
        if (data.length) {
          setSelectedInvestigationId(data[0].id);
        }
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  useEffect(() => {
    const requestedId = searchParams.get("finding");
    if (!requestedId) {
      return;
    }
    setSelectedId(requestedId);
  }, [searchParams]);

  useEffect(() => {
    if (!selectedId) {
      setDetail(null);
      return;
    }
    getJson<FindingDetail>(`/api/v1/findings/${selectedId}`)
      .then((data) => {
        setDetail(data);
        setNoteDraft(data.analyst_note ?? "");
      })
      .catch((err: Error) => setError(err.message));
  }, [selectedId]);

  async function saveFinding(status: string) {
    if (!detail) {
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const updated = await patchJson<
        FindingDetail,
        { status: string; analyst_note: string }
      >(`/api/v1/findings/${detail.id}`, {
        status,
        analyst_note: noteDraft,
      });
      setDetail(updated);
      await loadFindings(updated.id);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function linkFindingToInvestigation() {
    if (!detail || !selectedInvestigationId) {
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await postJson<Investigation, Record<string, never>>(
        `/api/v1/investigations/${selectedInvestigationId}/link-finding/${detail.id}`,
        {},
      );
      const refreshed = await getJson<Investigation[]>("/api/v1/investigations");
      setInvestigations(refreshed);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  const filteredFindings =
    filter === "all"
      ? findings
      : findings.filter((finding) => finding.severity === filter);

  const investigationCountByFinding = useMemo(() => {
    const counts: Record<string, number> = {};
    for (const investigation of investigations) {
      for (const findingId of investigation.related_finding_ids) {
        counts[findingId] = (counts[findingId] ?? 0) + 1;
      }
    }
    return counts;
  }, [investigations]);

  const groupedObservables = detail?.observables.reduce<Record<string, string[]>>((groups, observable) => {
    const existing = groups[observable.type] ?? [];
    groups[observable.type] = [...existing, observable.value];
    return groups;
  }, {});

  return (
    <section>
      <div className="page-header">
        <div>
          <p className="eyebrow">Queue</p>
          <h2>Findings Console</h2>
        </div>
        <div className="toolbar">
          <button
            className={filter === "all" ? "toolbar-button active" : "toolbar-button"}
            onClick={() => setFilter("all")}
          >
            All
          </button>
          <button
            className={filter === "high" ? "toolbar-button active" : "toolbar-button"}
            onClick={() => setFilter("high")}
          >
            High
          </button>
          <button
            className={filter === "medium" ? "toolbar-button active" : "toolbar-button"}
            onClick={() => setFilter("medium")}
          >
            Medium
          </button>
          <button
            className={filter === "low" ? "toolbar-button active" : "toolbar-button"}
            onClick={() => setFilter("low")}
          >
            Low
          </button>
        </div>
      </div>

      <div className="split-layout">
        <div className="table card">
          <div className="table-head">
            <span>Severity</span>
            <span>Title</span>
            <span>Asset</span>
            <span>Source</span>
          </div>
          {filteredFindings.map((finding) => (
            <button
              className={`table-row interactive-row ${selectedId === finding.id ? "selected" : ""}`}
              key={finding.id}
              onClick={() => {
                setSelectedId(finding.id);
                setSearchParams({ finding: finding.id });
              }}
              type="button"
            >
              <span className={`severity ${finding.severity}`}>{finding.severity}</span>
              <span>
                {finding.title}
                {investigationCountByFinding[finding.id] ? (
                  <small className="meta-row">
                    linked to {investigationCountByFinding[finding.id]} investigation(s)
                  </small>
                ) : null}
              </span>
              <span>{finding.affected_asset}</span>
              <span>
                {finding.source_name}
                <br />
                <small className={`status ${finding.status}`}>{finding.status}</small>
              </span>
            </button>
          ))}
          {!filteredFindings.length && !error ? (
            <p className="empty-state">No findings for this filter.</p>
          ) : null}
          {error ? <p className="feedback error">{error}</p> : null}
        </div>

        <div className="card detail-panel">
          <h3>Selected finding</h3>
          {detail ? (
            <>
              <div className="detail-grid">
                <div>
                  <p className="meta-label">Severity</p>
                  <p className={`severity ${detail.severity}`}>{detail.severity}</p>
                </div>
                <div>
                  <p className="meta-label">Status</p>
                  <p className={`status ${detail.status}`}>{detail.status}</p>
                </div>
                <div>
                  <p className="meta-label">Type</p>
                  <p>{detail.finding_type}</p>
                </div>
                <div>
                  <p className="meta-label">Source</p>
                  <p>{detail.source_name}</p>
                </div>
                <div>
                  <p className="meta-label">Asset</p>
                  <p>{detail.affected_asset}</p>
                </div>
              </div>
              <div className="toolbar">
                {["triage", "investigating", "resolved", "suppressed"].map((status) => (
                  <button
                    className={detail.status === status ? "toolbar-button active" : "toolbar-button"}
                    disabled={busy}
                    key={status}
                    onClick={() => saveFinding(status)}
                    type="button"
                  >
                    {status}
                  </button>
                ))}
              </div>
              <h4>{detail.title}</h4>
              <p>{detail.summary}</p>
              <p className="meta-row">Analyst notes</p>
              <textarea
                className="note-area"
                onChange={(event) => setNoteDraft(event.target.value)}
                placeholder="Add triage context, false-positive rationale, remediation notes, or analyst handoff details."
                rows={6}
                value={noteDraft}
              />
              <div className="toolbar">
                <button
                  className="toolbar-button"
                  disabled={busy}
                  onClick={() => saveFinding(detail.status)}
                  type="button"
                >
                  {busy ? "Saving..." : "Save note"}
                </button>
              </div>
              <p className="meta-row">Investigation link</p>
              <div className="toolbar">
                <select
                  className="toolbar-select"
                  onChange={(event) => setSelectedInvestigationId(event.target.value)}
                  value={selectedInvestigationId}
                >
                  <option value="">Select investigation</option>
                  {investigations.map((investigation) => (
                    <option key={investigation.id} value={investigation.id}>
                      {investigation.title}
                    </option>
                  ))}
                </select>
                <button
                  className="toolbar-button"
                  disabled={busy || !selectedInvestigationId}
                  onClick={() => linkFindingToInvestigation()}
                  type="button"
                >
                  Link to investigation
                </button>
              </div>
              {selectedInvestigationId ? (
                <p className="meta-row">
                  Linked findings in case:{" "}
                  {investigations
                    .find((investigation) => investigation.id === selectedInvestigationId)
                    ?.related_finding_ids.join(", ") || "none"}
                </p>
              ) : null}
              {detail.id && investigationCountByFinding[detail.id] ? (
                <p className="meta-row">
                  Present in {investigationCountByFinding[detail.id]} investigation(s)
                </p>
              ) : null}
              {detail.reviewed_at ? (
                <p className="meta-row">
                  Last reviewed: {new Date(detail.reviewed_at).toLocaleString()}
                </p>
              ) : null}
              <p className="meta-row">Recommended action</p>
              <p>{detail.recommended_action}</p>
              <div className="tag-row">
                {detail.tags.map((tag) => (
                  <span className="tag" key={tag}>
                    {tag}
                  </span>
                ))}
              </div>
              <div className="observable-list">
                <p className="meta-label">Observables</p>
                {detail.observables.length ? (
                  Object.entries(groupedObservables ?? {}).map(([type, values]) => (
                    <div className="observable-group" key={type}>
                      <p className="meta-label">{type.split("_").join(" ")}</p>
                      {values.map((value) => (
                        <div className="observable-row" key={`${type}:${value}`}>
                          <span>{type}</span>
                          <strong>{value}</strong>
                        </div>
                      ))}
                    </div>
                  ))
                ) : (
                  <p className="empty-state">No observables extracted.</p>
                )}
              </div>
              <div className="observable-list">
                <p className="meta-label">Correlation</p>
                {detail.correlations.length ? (
                  detail.correlations.map((correlation) => (
                    <div className="observable-row" key={`${correlation.type}:${correlation.value}`}>
                      <span>{correlation.type}</span>
                      <div>
                        <strong>{correlation.value}</strong>
                        <p className="meta-row">
                          Seen in {correlation.finding_count} finding(s)
                        </p>
                        <p className="meta-row">
                          Related IDs: {correlation.related_finding_ids.join(", ")}
                        </p>
                      </div>
                    </div>
                  ))
                ) : (
                  <p className="empty-state">No repeated artifacts found yet.</p>
                )}
              </div>
            </>
          ) : (
            <p className="empty-state">Select a finding to inspect it.</p>
          )}
        </div>
      </div>
    </section>
  );
}
