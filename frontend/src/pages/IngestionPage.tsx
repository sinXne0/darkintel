import { type FormEvent, useState } from "react";

import { postForm, postJson, type IngestionResult } from "../lib/api";


export function IngestionPage() {
  const [manualContent, setManualContent] = useState("");
  const [rssUrl, setRssUrl] = useState("");
  const [htmlUrl, setHtmlUrl] = useState("");
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [result, setResult] = useState<IngestionResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submitManual(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const data = await postJson<IngestionResult, { source_name: string; content: string; content_type: string }>(
        "/api/v1/ingestion/simulate",
        {
          source_name: "manual_import",
          content: manualContent,
          content_type: "text/plain",
        },
      );
      setResult(data);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function submitRss(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const data = await postJson<IngestionResult, { url: string }>(
        "/api/v1/ingestion/rss",
        { url: rssUrl },
      );
      setResult(data);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function submitHtml(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const data = await postJson<IngestionResult, { url: string }>(
        "/api/v1/ingestion/html",
        { url: htmlUrl },
      );
      setResult(data);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function submitUpload(event: FormEvent) {
    event.preventDefault();
    if (!uploadFile) {
      setError("Choose a file first.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append("source_name", "manual_upload");
      formData.append("file", uploadFile);
      const data = await postForm<IngestionResult>("/api/v1/ingestion/upload", formData);
      setResult(data);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section>
      <div className="page-header">
        <div>
          <p className="eyebrow">Operations</p>
          <h2>Collection Console</h2>
        </div>
      </div>

      <div className="card section-intro">
        <h3>Inbound channels</h3>
        <p>
          Push raw evidence, point the system at an RSS feed, or scrape a public
          page for metadata. Each successful run creates findings and alert records.
        </p>
      </div>

      <div className="ingestion-grid">
        <form className="card form-stack" onSubmit={submitManual}>
          <h3>Manual text</h3>
          <textarea
            value={manualContent}
            onChange={(event) => setManualContent(event.target.value)}
            placeholder="alice@example.com leaked"
            rows={7}
          />
          <button type="submit" disabled={busy || !manualContent.trim()}>
            Run manual import
          </button>
        </form>

        <form className="card form-stack" onSubmit={submitRss}>
          <h3>RSS feed</h3>
          <input
            type="url"
            value={rssUrl}
            onChange={(event) => setRssUrl(event.target.value)}
            placeholder="https://example.com/feed.xml"
          />
          <button type="submit" disabled={busy || !rssUrl.trim()}>
            Ingest RSS
          </button>
        </form>

        <form className="card form-stack" onSubmit={submitHtml}>
          <h3>HTML page</h3>
          <input
            type="url"
            value={htmlUrl}
            onChange={(event) => setHtmlUrl(event.target.value)}
            placeholder="https://example.com/public-page"
          />
          <button type="submit" disabled={busy || !htmlUrl.trim()}>
            Ingest HTML
          </button>
        </form>

        <form className="card form-stack" onSubmit={submitUpload}>
          <h3>File upload</h3>
          <input
            type="file"
            accept=".txt,.csv,.json"
            onChange={(event) => setUploadFile(event.target.files?.[0] ?? null)}
          />
          <button type="submit" disabled={busy || !uploadFile}>
            Upload evidence
          </button>
        </form>
      </div>

      {error ? <p className="feedback error">{error}</p> : null}
      {result ? (
        <div className="card result-card">
          <h3>Latest collection result</h3>
          <p>Source: {result.source_name}</p>
          <p>Created findings: {result.finding_count}</p>
          <p>Created IDs: {result.finding_ids.join(", ") || "none"}</p>
          <div>
            <strong>Preview</strong>
            {result.preview_titles.map((title) => (
              <p key={title} className="meta-row">
                {title}
              </p>
            ))}
          </div>
        </div>
      ) : null}
    </section>
  );
}
