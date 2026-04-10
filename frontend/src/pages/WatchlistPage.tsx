import { type FormEvent, useEffect, useState } from "react";

import { getJson, postJson, type WatchlistItem } from "../lib/api";


export function WatchlistPage() {
  const [items, setItems] = useState<WatchlistItem[]>([]);
  const [assetType, setAssetType] = useState("domain");
  const [assetValue, setAssetValue] = useState("");
  const [label, setLabel] = useState("");
  const [notes, setNotes] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function loadItems() {
    try {
      const data = await getJson<WatchlistItem[]>("/api/v1/watchlist");
      setItems(data);
    } catch (err) {
      setError((err as Error).message);
    }
  }

  useEffect(() => {
    loadItems();
  }, []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      await postJson<WatchlistItem, { asset_type: string; asset_value: string; label: string; notes: string; enabled: boolean }>(
        "/api/v1/watchlist",
        {
          asset_type: assetType,
          asset_value: assetValue,
          label,
          notes,
          enabled: true,
        },
      );
      setAssetValue("");
      setLabel("");
      setNotes("");
      await loadItems();
    } catch (err) {
      setError((err as Error).message);
    }
  }

  return (
    <section>
      <div className="page-header">
        <div>
          <p className="eyebrow">Tracking</p>
          <h2>Watchlist Control</h2>
        </div>
      </div>

      <div className="split-layout">
        <form className="card form-stack" onSubmit={submit}>
          <h3>Add monitored asset</h3>
          <select value={assetType} onChange={(event) => setAssetType(event.target.value)}>
            <option value="domain">Domain</option>
            <option value="email">Email</option>
            <option value="keyword">Keyword</option>
          </select>
          <input
            value={assetValue}
            onChange={(event) => setAssetValue(event.target.value)}
            placeholder="example.com"
          />
          <input
            value={label}
            onChange={(event) => setLabel(event.target.value)}
            placeholder="Primary domain"
          />
          <textarea
            value={notes}
            onChange={(event) => setNotes(event.target.value)}
            rows={4}
            placeholder="Why this asset matters"
          />
          <button type="submit" disabled={!assetValue.trim() || !label.trim()}>
            Add to watchlist
          </button>
          {error ? <p className="feedback error">{error}</p> : null}
        </form>

        <div className="card">
          <h3>Active watchlist</h3>
          <div className="compact-list">
            {items.map((item) => (
              <div className="compact-row" key={item.id}>
                <span className="pill">{item.asset_type}</span>
                <div>
                  <strong>{item.asset_value}</strong>
                  <p className="meta-row">{item.label}</p>
                  {item.notes ? <p className="meta-row">{item.notes}</p> : null}
                </div>
              </div>
            ))}
            {!items.length ? <p className="empty-state">No tracked assets yet.</p> : null}
          </div>
        </div>
      </div>
    </section>
  );
}
