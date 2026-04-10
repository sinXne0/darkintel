import { type FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getJson, patchJson, postJson, type Investigation } from "../lib/api";

export function InvestigationsPage() {
  const [investigations, setInvestigations] = useState<Investigation[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [title, setTitle] = useState("");
  const [target, setTarget] = useState("");
  const [hypothesis, setHypothesis] = useState("");
  const [notes, setNotes] = useState("");
  const [relatedFindingIds, setRelatedFindingIds] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function loadInvestigations(preferredId?: string | null) {
    try {
      const data = await getJson<Investigation[]>("/api/v1/investigations");
      setInvestigations(data);
      if (!data.length) {
        setSelectedId(null);
        return;
      }
      const nextSelectedId =
        preferredId && data.find((item) => item.id === preferredId) ? preferredId : data[0].id;
      setSelectedId(nextSelectedId);
    } catch (err) {
      setError((err as Error).message);
    }
  }

  useEffect(() => {
    loadInvestigations();
  }, []);

  useEffect(() => {
    const active = investigations.find((item) => item.id === selectedId);
    if (!active) {
      setHypothesis("");
      setNotes("");
      setRelatedFindingIds("");
      return;
    }
    setHypothesis(active.hypothesis);
    setNotes(active.notes);
    setRelatedFindingIds(active.related_finding_ids.join(", "));
  }, [investigations, selectedId]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      const created = await postJson<
        Investigation,
        {
          title: string;
          target: string;
          hypothesis: string;
          notes: string;
          related_finding_ids: string[];
          status: string;
        }
      >("/api/v1/investigations", {
        title,
        target,
        hypothesis,
        notes,
        related_finding_ids: relatedFindingIds.split(",").map((item) => item.trim()).filter(Boolean),
        status: "active",
      });
      setTitle("");
      setTarget("");
      setHypothesis("");
      setNotes("");
      setRelatedFindingIds("");
      await loadInvestigations(created.id);
    } catch (err) {
      setError((err as Error).message);
    }
  }

  async function save(status: string) {
    if (!selectedId) {
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await patchJson<
        Investigation,
        { hypothesis: string; notes: string; related_finding_ids: string[]; status: string }
      >(`/api/v1/investigations/${selectedId}`, {
        hypothesis,
        notes,
        related_finding_ids: relatedFindingIds.split(",").map((item) => item.trim()).filter(Boolean),
        status,
      });
      await loadInvestigations(selectedId);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  const selected = investigations.find((item) => item.id === selectedId) ?? null;

  return (
    <section>
      <div className="page-header">
        <div>
          <p className="eyebrow">Casework</p>
          <h2>Investigations</h2>
        </div>
      </div>

      <div className="split-layout">
        <form className="card form-stack" onSubmit={submit}>
          <h3>Open investigation</h3>
          <input value={title} onChange={(event) => setTitle(event.target.value)} placeholder="Extortion lead" />
          <input value={target} onChange={(event) => setTarget(event.target.value)} placeholder="Target artifact or subject" />
          <textarea
            value={hypothesis}
            onChange={(event) => setHypothesis(event.target.value)}
            rows={4}
            placeholder="Initial hypothesis"
          />
          <textarea
            value={notes}
            onChange={(event) => setNotes(event.target.value)}
            rows={5}
            placeholder="Working notes"
          />
          <input
            value={relatedFindingIds}
            onChange={(event) => setRelatedFindingIds(event.target.value)}
            placeholder="Related finding IDs, comma-separated"
          />
          <button type="submit" disabled={!title.trim() || !target.trim()}>
            Create investigation
          </button>
        </form>

        <div className="card detail-panel">
          <h3>Active workspace</h3>
          {selected ? (
            <>
              <div className="toolbar">
                {investigations.map((item) => (
                  <button
                    className={item.id === selected.id ? "toolbar-button active" : "toolbar-button"}
                    key={item.id}
                    onClick={() => setSelectedId(item.id)}
                    type="button"
                  >
                    {item.title}
                  </button>
                ))}
              </div>
              <p className="meta-row">Target</p>
              <strong>{selected.target}</strong>
              <p className="meta-row">Status</p>
              <p className={`status ${selected.status}`}>{selected.status}</p>
              <p className="meta-row">Hypothesis</p>
              <textarea
                className="note-area"
                value={hypothesis}
                onChange={(event) => setHypothesis(event.target.value)}
                rows={5}
              />
              <p className="meta-row">Notes</p>
              <textarea
                className="note-area"
                value={notes}
                onChange={(event) => setNotes(event.target.value)}
                rows={8}
              />
              <p className="meta-row">Related findings</p>
              <textarea
                className="note-area"
                value={relatedFindingIds}
                onChange={(event) => setRelatedFindingIds(event.target.value)}
                rows={3}
              />
              {selected.related_finding_ids.length ? (
                <div className="linked-findings">
                  <p className="meta-row">Linked findings</p>
                  {selected.related_finding_ids.map((findingId) => (
                    <Link className="linked-finding" key={findingId} to={`/findings?finding=${findingId}`}>
                      {findingId}
                    </Link>
                  ))}
                </div>
              ) : null}
              <div className="toolbar">
                {["active", "paused", "closed"].map((status) => (
                  <button
                    className={selected.status === status ? "toolbar-button active" : "toolbar-button"}
                    disabled={busy}
                    key={status}
                    onClick={() => save(status)}
                    type="button"
                  >
                    {status}
                  </button>
                ))}
              </div>
              <p className="meta-row">
                Updated: {new Date(selected.updated_at).toLocaleString()}
              </p>
            </>
          ) : (
            <p className="empty-state">Open an investigation to start a solo workspace.</p>
          )}
        </div>
      </div>

      {error ? <p className="feedback error">{error}</p> : null}
    </section>
  );
}
