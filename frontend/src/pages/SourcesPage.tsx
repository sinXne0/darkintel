import { type FormEvent, useEffect, useState } from "react";

import {
  deleteJson,
  getJson,
  patchJson,
  postJson,
  type DueSourceRunSummary,
  type Source,
  type SourcePreset,
  type SourceRun,
} from "../lib/api";

export function SourcesPage() {
  const [sources, setSources] = useState<Source[]>([]);
  const [presets, setPresets] = useState<SourcePreset[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [presetKey, setPresetKey] = useState("alienvault_otx");
  const [description, setDescription] = useState("");
  const [secretValue, setSecretValue] = useState("");
  const [runInputs, setRunInputs] = useState<Record<string, string>>({});
  const [runResult, setRunResult] = useState<string | null>(null);
  const [runHistory, setRunHistory] = useState<Record<string, SourceRun[]>>({});
  const [busySourceId, setBusySourceId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [scheduleInputs, setScheduleInputs] = useState<Record<string, string>>({});
  const [defaultIndicators, setDefaultIndicators] = useState<Record<string, string>>({});

  async function loadSources() {
    try {
      setLoading(true);
      const [sourceData, presetData] = await Promise.all([
        getJson<Source[]>("/api/v1/sources"),
        getJson<SourcePreset[]>("/api/v1/sources/presets"),
      ]);
      setSources(sourceData);
      setPresets(presetData);
      setScheduleInputs(
        Object.fromEntries(
          sourceData.map((source) => [source.id, source.schedule_minutes?.toString() ?? ""]),
        ),
      );
      setDefaultIndicators(
        Object.fromEntries(
          sourceData.map((source) => [source.id, source.default_indicator ?? ""]),
        ),
      );
      const historyEntries = await Promise.all(
        sourceData
          .filter((source) => source.mode === "api")
          .map(async (source) => [
            source.id,
            await getJson<SourceRun[]>(`/api/v1/sources/${source.id}/runs`),
          ] as const),
      );
      setRunHistory(Object.fromEntries(historyEntries));
      if (presetData.length > 0 && !presetData.find((item) => item.key === presetKey)) {
        setPresetKey(presetData[0].key);
      }
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadSources();
  }, []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    const selectedPreset = presets.find((item) => item.key === presetKey);
    if (!selectedPreset) {
      setError("Choose a free API preset.");
      return;
    }
    try {
      await postJson<
        Source,
        {
          preset_key: string;
          name: string;
          category: string;
          description: string;
          endpoint_url: string | null;
          auth_type: string | null;
          secret_value: string | null;
          enabled: boolean;
        }
      >("/api/v1/sources", {
        preset_key: selectedPreset.key,
        name: selectedPreset.name,
        category: selectedPreset.category,
        description: description.trim() || selectedPreset.description,
        endpoint_url: selectedPreset.endpoint_url,
        auth_type: selectedPreset.auth_type ?? null,
        secret_value: secretValue.trim() || null,
        enabled: true,
      });
      setDescription("");
      setSecretValue("");
      await loadSources();
    } catch (err) {
      setError((err as Error).message);
    }
  }

  const selectedPreset = presets.find((item) => item.key === presetKey) ?? null;

  async function runSource(source: Source) {
    const indicator = runInputs[source.id]?.trim() ?? "";
    if (!indicator) {
      setError("Enter an indicator before running a source.");
      return;
    }
    setError(null);
    setRunResult(null);
    setBusySourceId(source.id);
    try {
      const result = await postJson<
        { source_name: string; finding_count: number; finding_ids: string[] },
        { indicator: string }
      >(`/api/v1/sources/${source.id}/run`, {
        indicator,
      });
      setRunResult(
        `${result.source_name} created ${result.finding_count} finding(s): ${result.finding_ids.join(", ")}`
      );
      await loadSources();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusySourceId(null);
    }
  }

  async function toggleSource(source: Source) {
    setError(null);
    setRunResult(null);
    setBusySourceId(source.id);
    try {
      await patchJson<
        Source,
        { enabled: boolean; default_indicator: string | null; schedule_minutes: number | null }
      >(`/api/v1/sources/${source.id}`, {
        enabled: !source.enabled,
        default_indicator: defaultIndicators[source.id]?.trim() || null,
        schedule_minutes: scheduleInputs[source.id] ? Number(scheduleInputs[source.id]) : null,
      });
      await loadSources();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusySourceId(null);
    }
  }

  async function saveSchedule(source: Source) {
    setError(null);
    setRunResult(null);
    setBusySourceId(source.id);
    try {
      await patchJson<
        Source,
        { enabled: boolean; default_indicator: string | null; schedule_minutes: number | null }
      >(`/api/v1/sources/${source.id}`, {
        enabled: source.enabled,
        default_indicator: defaultIndicators[source.id]?.trim() || null,
        schedule_minutes: scheduleInputs[source.id] ? Number(scheduleInputs[source.id]) : null,
      });
      await loadSources();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusySourceId(null);
    }
  }

  async function runDueSources() {
    setError(null);
    setRunResult(null);
    try {
      const result = await postJson<DueSourceRunSummary, Record<string, never>>(
        "/api/v1/sources/run-due",
        {},
      );
      setRunResult(
        `Due run complete: attempted ${result.attempted}, succeeded ${result.succeeded}, failed ${result.failed}, skipped ${result.skipped}, findings ${result.finding_count}`,
      );
      await loadSources();
    } catch (err) {
      setError((err as Error).message);
    }
  }

  async function removeSource(source: Source) {
    setError(null);
    setRunResult(null);
    setBusySourceId(source.id);
    try {
      await deleteJson(`/api/v1/sources/${source.id}`);
      await loadSources();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusySourceId(null);
    }
  }

  return (
    <section>
      <div className="page-header">
        <div>
          <p className="eyebrow">Inputs</p>
          <h2>Source Registry</h2>
        </div>
        <div className="toolbar">
          <button className="toolbar-button" onClick={() => runDueSources()} type="button">
            Run Due Sources
          </button>
        </div>
      </div>

      <div className="card section-intro">
        <h3>Supported free API sites</h3>
        <p>
          These are the sites you can add directly in the UI right now. Pick one from
          the catalog below, then register it with an optional API key if the service
          supports one.
        </p>
      </div>

      <div className="source-grid preset-grid">
        {presets.map((preset) => (
          <article className="card preset-card" key={preset.key}>
            <p className="pill">free api</p>
            <h3>{preset.name}</h3>
            <p>{preset.description}</p>
            <p className="meta-row">Category: {preset.category}</p>
            <p className="meta-row">Endpoint: {preset.endpoint_url}</p>
            <p className="meta-row">Auth: {preset.auth_type ?? "none"}</p>
            <p className="meta-row">Expected input: {preset.indicator_label}</p>
            <button
              className="toolbar-button"
              onClick={() => setPresetKey(preset.key)}
              type="button"
            >
              Add this API
            </button>
          </article>
        ))}
      </div>

      <div className="split-layout">
        <form className="card form-stack" onSubmit={submit}>
          <h3>Register selected API</h3>
          <select value={presetKey} onChange={(event) => setPresetKey(event.target.value)}>
            {presets.map((preset) => (
              <option key={preset.key} value={preset.key}>
                {preset.name}
              </option>
            ))}
          </select>
          {selectedPreset ? (
            <div className="card inset-card">
              <p className="meta-row">Category: {selectedPreset.category}</p>
              <p className="meta-row">Endpoint: {selectedPreset.endpoint_url}</p>
              <p className="meta-row">
                Auth: {selectedPreset.auth_type ?? "none"}
              </p>
              <p className="meta-row">Expected input: {selectedPreset.indicator_label}</p>
            </div>
          ) : null}
          <textarea
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            rows={4}
            placeholder="Optional local note about how you want to use this free API."
          />
          <input
            value={secretValue}
            onChange={(event) => setSecretValue(event.target.value)}
            placeholder="Optional token or key"
            type="password"
          />
          <button type="submit" disabled={!selectedPreset}>
            Add free API
          </button>
          <p className="meta-row">
            Only curated free APIs are supported here. This keeps the app focused on integrations that improve coverage without adding paid-service assumptions.
          </p>
        </form>

        <div className="source-grid">
          {sources.map((source) => (
            <article className="card" key={source.name}>
              <p className="pill">{source.mode}</p>
              <h3>{source.name}</h3>
              <p>{source.description}</p>
              <p className="meta-row">Category: {source.category}</p>
              <p className="meta-row">Enabled: {source.enabled ? "yes" : "no"}</p>
              {source.endpoint_url ? (
                <p className="meta-row">Endpoint: {source.endpoint_url}</p>
              ) : null}
              {source.auth_type ? (
                <p className="meta-row">
                  Auth: {source.auth_type}
                  {source.has_secret ? " configured" : " not set"}
                </p>
              ) : null}
              {source.indicator_label ? (
                <p className="meta-row">Expected input: {source.indicator_label}</p>
              ) : null}
              {source.last_run_status ? (
                <p className={`meta-row status ${source.last_run_status}`}>
                  Last run: {source.last_run_status}
                </p>
              ) : null}
              {source.last_run_at ? (
                <p className="meta-row">
                  Last run at: {new Date(source.last_run_at).toLocaleString()}
                </p>
              ) : null}
              {source.last_run_message ? (
                <p className="meta-row">{source.last_run_message}</p>
              ) : null}
              {source.last_success_at ? (
                <p className="meta-row">
                  Last success: {new Date(source.last_success_at).toLocaleString()}
                </p>
              ) : null}
              {source.last_failure_at ? (
                <p className="meta-row">
                  Last failure: {new Date(source.last_failure_at).toLocaleString()}
                </p>
              ) : null}
              {source.schedule_minutes ? (
                <p className="meta-row">Cadence: every {source.schedule_minutes} minute(s)</p>
              ) : null}
              {source.default_indicator ? (
                <p className="meta-row">Default indicator: {source.default_indicator}</p>
              ) : null}
              {source.next_run_at ? (
                <p className="meta-row">
                  Next run: {new Date(source.next_run_at).toLocaleString()}
                </p>
              ) : null}
              <div className="toolbar">
                <button
                  className="toolbar-button"
                  disabled={busySourceId === source.id}
                  onClick={() => toggleSource(source)}
                  type="button"
                >
                  {source.enabled ? "Disable" : "Enable"}
                </button>
                {source.mode === "api" ? (
                  <button
                    className="toolbar-button danger"
                    disabled={busySourceId === source.id}
                    onClick={() => removeSource(source)}
                    type="button"
                  >
                    Remove API
                  </button>
                ) : null}
              </div>
              {source.mode === "api" ? (
                <div className="form-stack">
                  <input
                    value={defaultIndicators[source.id] ?? ""}
                    onChange={(event) =>
                      setDefaultIndicators((current) => ({
                        ...current,
                        [source.id]: event.target.value,
                      }))
                    }
                    placeholder={`Default ${source.indicator_label ?? "indicator"} for scheduled runs`}
                  />
                  <input
                    min={5}
                    onChange={(event) =>
                      setScheduleInputs((current) => ({
                        ...current,
                        [source.id]: event.target.value,
                      }))
                    }
                    placeholder="Schedule minutes"
                    type="number"
                    value={scheduleInputs[source.id] ?? ""}
                  />
                  <button
                    disabled={busySourceId === source.id}
                    type="button"
                    onClick={() => saveSchedule(source)}
                  >
                    {busySourceId === source.id ? "Working..." : "Save Schedule"}
                  </button>
                  <input
                    value={runInputs[source.id] ?? ""}
                    onChange={(event) =>
                      setRunInputs((current) => ({
                        ...current,
                        [source.id]: event.target.value,
                      }))
                    }
                    placeholder={source.indicator_label ?? "Indicator to query"}
                  />
                  <button
                    disabled={busySourceId === source.id || !source.enabled}
                    type="button"
                    onClick={() => runSource(source)}
                  >
                    {busySourceId === source.id ? "Working..." : "Run API"}
                  </button>
                  <div className="run-history">
                    <p className="meta-label">Recent runs</p>
                    {(runHistory[source.id] ?? []).slice(0, 3).map((run) => (
                      <div className="observable-row" key={run.id}>
                        <span className={`status ${run.status}`}>{run.status}</span>
                        <div>
                          <strong>{run.indicator}</strong>
                          <p className="meta-row">
                            {new Date(run.created_at).toLocaleString()} | findings: {run.finding_count}
                          </p>
                          <p className="meta-row">{run.message}</p>
                        </div>
                      </div>
                    ))}
                    {!(runHistory[source.id] ?? []).length ? (
                      <p className="empty-state">No runs recorded yet.</p>
                    ) : null}
                  </div>
                </div>
              ) : null}
            </article>
          ))}
        </div>
      </div>
      {!sources.length && !error && !loading ? (
        <p className="empty-state">No sources configured.</p>
      ) : null}
      {loading ? <p className="empty-state">Loading source registry...</p> : null}
      {error ? <p className="feedback error">{error}</p> : null}
      {runResult ? <p className="feedback">{runResult}</p> : null}
    </section>
  );
}
