import { useEffect, useState } from "react";

import { getJson, type Alert, type Finding, type Source, type Summary, type WatchlistItem } from "../lib/api";

export function DashboardPage() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [findings, setFindings] = useState<Finding[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [watchlist, setWatchlist] = useState<WatchlistItem[]>([]);
  const [sources, setSources] = useState<Source[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      getJson<Summary>("/api/v1/findings/summary"),
      getJson<Finding[]>("/api/v1/findings"),
      getJson<Alert[]>("/api/v1/alerts"),
      getJson<WatchlistItem[]>("/api/v1/watchlist"),
      getJson<Source[]>("/api/v1/sources"),
    ])
      .then(([summaryData, findingsData, alertsData, watchlistData, sourceData]) => {
        setSummary(summaryData);
        setFindings(findingsData);
        setAlerts(alertsData);
        setWatchlist(watchlistData);
        setSources(sourceData);
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  const scheduledSources = sources.filter((source) => source.mode === "api" && source.schedule_minutes);
  const failingSources = scheduledSources.filter((source) => source.last_run_status === "failed");
  const healthySources = scheduledSources.filter((source) => source.last_run_status === "success");
  const overdueSources = scheduledSources.filter((source) => {
    if (!source.next_run_at) {
      return false;
    }
    return new Date(source.next_run_at).getTime() < Date.now();
  });

  const cards = [
    { label: "Critical", value: String(summary?.critical ?? "-") },
    { label: "High", value: String(summary?.high ?? "-") },
    { label: "Medium", value: String(summary?.medium ?? "-") },
    { label: "Active", value: String(summary?.active ?? "-") },
    { label: "Suppressed", value: String(summary?.suppressed ?? "-") },
    { label: "Scheduled", value: String(scheduledSources.length) },
    { label: "Overdue", value: String(overdueSources.length) },
    { label: "Alerts", value: String(alerts.length) },
    { label: "Tracked", value: String(watchlist.length) },
    { label: "Total", value: String(summary?.total ?? "-") },
  ];

  return (
    <section>
      <div className="page-header">
        <div>
          <p className="eyebrow">Command Deck</p>
          <h2>Arasaka Exposure Monitor</h2>
        </div>
      </div>

      <div className="stats-grid">
        {cards.map((item) => (
          <article key={item.label} className="card stat-card">
            <span>{item.label}</span>
            <strong>{item.value}</strong>
          </article>
        ))}
      </div>

      <div className="dashboard-grid">
        <div className="card mission-card">
          <h3>Operational posture</h3>
          <p>
            Ingestion runs through manual evidence, RSS feeds, and HTML metadata
            collection. Each record is classified, stored, and pushed into the
            alert queue.
          </p>
          <div className="signal-list">
            <div className="signal-row">
              <span>Recent findings</span>
              <strong>{findings.length}</strong>
            </div>
            <div className="signal-row">
              <span>Alert records</span>
              <strong>{alerts.length}</strong>
            </div>
            <div className="signal-row">
              <span>Collection modes</span>
              <strong>text / rss / html / upload</strong>
            </div>
            <div className="signal-row">
              <span>Healthy scheduled sources</span>
              <strong>{healthySources.length}</strong>
            </div>
            <div className="signal-row">
              <span>Failing scheduled sources</span>
              <strong>{failingSources.length}</strong>
            </div>
          </div>
        </div>

        <div className="card">
          <h3>Recent findings</h3>
          <div className="compact-list">
            {findings.slice(0, 5).map((finding) => (
              <div className="compact-row" key={finding.id}>
                <span className={`severity ${finding.severity}`}>{finding.severity}</span>
                <div>
                  <strong>{finding.title}</strong>
                  <p className="meta-row">{finding.affected_asset} via {finding.source_name}</p>
                </div>
              </div>
            ))}
            {!findings.length ? <p className="empty-state">No findings loaded.</p> : null}
          </div>
        </div>

        <div className="card">
          <h3>Alert stream</h3>
          <div className="compact-list">
            {alerts.slice(0, 5).map((alert) => (
              <div className="compact-row" key={alert.id}>
                <span className={`status ${alert.delivery_status}`}>{alert.delivery_status}</span>
                <div>
                  <strong>{alert.channel}</strong>
                  <p className="meta-row">{alert.destination}</p>
                </div>
              </div>
            ))}
            {!alerts.length ? <p className="empty-state">No alerts recorded.</p> : null}
          </div>
        </div>

        <div className="card">
          <h3>Source health</h3>
          <div className="compact-list">
            {scheduledSources.slice(0, 5).map((source) => (
              <div className="compact-row" key={source.id}>
                <span className={`status ${source.last_run_status ?? "skipped"}`}>
                  {source.last_run_status ?? "idle"}
                </span>
                <div>
                  <strong>{source.name}</strong>
                  <p className="meta-row">
                    next: {source.next_run_at ? new Date(source.next_run_at).toLocaleString() : "not scheduled"}
                  </p>
                  {source.last_failure_at ? (
                    <p className="meta-row">
                      last failure: {new Date(source.last_failure_at).toLocaleString()}
                    </p>
                  ) : null}
                </div>
              </div>
            ))}
            {!scheduledSources.length ? (
              <p className="empty-state">No scheduled API sources configured.</p>
            ) : null}
          </div>
        </div>
      </div>

      {error ? <p className="feedback error">{error}</p> : null}
    </section>
  );
}
