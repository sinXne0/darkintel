import { type FormEvent, useEffect, useState } from "react";

import {
  deleteJson,
  getJson,
  patchJson,
  postJson,
  type SuppressionRule,
} from "../lib/api";

const FIELD_OPTIONS = [
  { value: "title", label: "Title" },
  { value: "content", label: "Content" },
  { value: "source_name", label: "Source name" },
  { value: "affected_asset", label: "Affected asset" },
];

const MATCH_OPTIONS = [
  { value: "contains", label: "Contains" },
  { value: "exact", label: "Exact" },
];

export function SuppressionRulesPage() {
  const [rules, setRules] = useState<SuppressionRule[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [name, setName] = useState("");
  const [fieldName, setFieldName] = useState("affected_asset");
  const [matchType, setMatchType] = useState("contains");
  const [pattern, setPattern] = useState("");
  const [reason, setReason] = useState("");
  const [busyRuleId, setBusyRuleId] = useState<string | null>(null);

  async function loadRules() {
    try {
      setRules(await getJson<SuppressionRule[]>("/api/v1/suppression-rules"));
    } catch (err) {
      setError((err as Error).message);
    }
  }

  useEffect(() => {
    loadRules();
  }, []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      await postJson<
        SuppressionRule,
        {
          name: string;
          field_name: string;
          match_type: string;
          pattern: string;
          reason: string;
          enabled: boolean;
        }
      >("/api/v1/suppression-rules", {
        name,
        field_name: fieldName,
        match_type: matchType,
        pattern,
        reason,
        enabled: true,
      });
      setName("");
      setPattern("");
      setReason("");
      await loadRules();
    } catch (err) {
      setError((err as Error).message);
    }
  }

  async function toggleRule(rule: SuppressionRule) {
    setError(null);
    setBusyRuleId(rule.id);
    try {
      await patchJson<SuppressionRule, { enabled: boolean }>(
        `/api/v1/suppression-rules/${rule.id}`,
        { enabled: !rule.enabled },
      );
      await loadRules();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusyRuleId(null);
    }
  }

  async function removeRule(rule: SuppressionRule) {
    setError(null);
    setBusyRuleId(rule.id);
    try {
      await deleteJson(`/api/v1/suppression-rules/${rule.id}`);
      await loadRules();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusyRuleId(null);
    }
  }

  return (
    <section>
      <div className="page-header">
        <div>
          <p className="eyebrow">Noise Control</p>
          <h2>Suppression Rules</h2>
        </div>
      </div>

      <div className="split-layout">
        <form className="card form-stack" onSubmit={submit}>
          <h3>Create suppression rule</h3>
          <input
            onChange={(event) => setName(event.target.value)}
            placeholder="Rule name"
            value={name}
          />
          <select onChange={(event) => setFieldName(event.target.value)} value={fieldName}>
            {FIELD_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
          <select onChange={(event) => setMatchType(event.target.value)} value={matchType}>
            {MATCH_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
          <input
            onChange={(event) => setPattern(event.target.value)}
            placeholder="Pattern to match"
            value={pattern}
          />
          <textarea
            onChange={(event) => setReason(event.target.value)}
            placeholder="Why this should be auto-suppressed"
            rows={4}
            value={reason}
          />
          <button disabled={!name.trim() || !pattern.trim()} type="submit">
            Add suppression rule
          </button>
          <p className="meta-row">
            Matching records are automatically marked suppressed during ingestion and excluded from alert delivery.
          </p>
        </form>

        <div className="source-grid">
          {rules.map((rule) => (
            <article className="card" key={rule.id}>
              <p className="pill">rule</p>
              <h3>{rule.name}</h3>
              <p className="meta-row">
                {rule.field_name} {rule.match_type} {rule.pattern}
              </p>
              <p>{rule.reason || "No analyst reason provided."}</p>
              <p className="meta-row">Enabled: {rule.enabled ? "yes" : "no"}</p>
              <p className="meta-row">
                Created: {new Date(rule.created_at).toLocaleString()}
              </p>
              <div className="toolbar">
                <button
                  className="toolbar-button"
                  disabled={busyRuleId === rule.id}
                  onClick={() => toggleRule(rule)}
                  type="button"
                >
                  {rule.enabled ? "Disable" : "Enable"}
                </button>
                <button
                  className="toolbar-button danger"
                  disabled={busyRuleId === rule.id}
                  onClick={() => removeRule(rule)}
                  type="button"
                >
                  Remove
                </button>
              </div>
            </article>
          ))}
          {!rules.length ? <p className="empty-state">No suppression rules configured.</p> : null}
        </div>
      </div>

      {error ? <p className="feedback error">{error}</p> : null}
    </section>
  );
}
