import { useEffect, useState } from "react";

import { getJson, type Alert } from "../lib/api";


export function AlertsPage() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getJson<Alert[]>("/api/v1/alerts")
      .then(setAlerts)
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <section>
      <div className="page-header">
        <div>
          <p className="eyebrow">Notifications</p>
          <h2>Alert Transit</h2>
        </div>
      </div>

      <div className="table card">
        <div className="table-head alert-grid">
          <span>Channel</span>
          <span>Destination</span>
          <span>Status</span>
          <span>Finding</span>
        </div>
        {alerts.map((alert) => (
          <div className="table-row alert-grid" key={alert.id}>
            <span>{alert.channel}</span>
            <span>{alert.destination}</span>
            <span className={`status ${alert.delivery_status}`}>{alert.delivery_status}</span>
            <span>{alert.finding_id.slice(0, 12)}</span>
          </div>
        ))}
        {!alerts.length && !error ? <p className="empty-state">No alerts recorded yet.</p> : null}
        {error ? <p className="feedback error">{error}</p> : null}
      </div>
    </section>
  );
}
