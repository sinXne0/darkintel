const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "";

async function readError(response: Response): Promise<never> {
  let message = `Request failed: ${response.status}`;

  try {
    const payload = await response.json();
    if (typeof payload?.detail === "string") {
      message = payload.detail;
    }
  } catch {
    // Keep the fallback status-only message if the response is not JSON.
  }

  throw new Error(message);
}

export async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`);
  if (!response.ok) {
    return readError(response);
  }
  return response.json() as Promise<T>;
}

export async function postJson<T, B>(path: string, body: B): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    return readError(response);
  }
  return response.json() as Promise<T>;
}

export async function patchJson<T, B>(path: string, body: B): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    return readError(response);
  }
  return response.json() as Promise<T>;
}

export async function deleteJson(path: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "DELETE",
  });
  if (!response.ok) {
    return readError(response);
  }
}

export async function postForm<T>(path: string, body: FormData): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    body,
  });
  if (!response.ok) {
    return readError(response);
  }
  return response.json() as Promise<T>;
}

export type Summary = {
  critical: number;
  high: number;
  medium: number;
  low: number;
  suppressed: number;
  active: number;
  total: number;
};

export type Finding = {
  id: string;
  finding_type: string;
  title: string;
  severity: string;
  confidence: number;
  source_name: string;
  affected_asset: string;
  status: string;
  first_seen_at: string;
};

export type Observable = {
  type: string;
  value: string;
};

export type ObservableCorrelation = {
  type: string;
  value: string;
  finding_count: number;
  related_finding_ids: string[];
};

export type FindingDetail = Finding & {
  summary: string;
  analyst_note: string;
  recommended_action: string;
  observables: Observable[];
  correlations: ObservableCorrelation[];
  tags: string[];
  reviewed_at?: string | null;
};

export type Source = {
  id: string;
  name: string;
  category: string;
  enabled: boolean;
  mode: string;
  description: string;
  endpoint_url?: string | null;
  auth_type?: string | null;
  has_secret: boolean;
  indicator_label?: string | null;
  default_indicator?: string | null;
  schedule_minutes?: number | null;
  last_run_status?: string | null;
  last_run_message?: string | null;
  last_run_at?: string | null;
  last_success_at?: string | null;
  last_failure_at?: string | null;
  next_run_at?: string | null;
};

export type SourcePreset = {
  key: string;
  name: string;
  category: string;
  description: string;
  endpoint_url: string;
  auth_type?: string | null;
  indicator_label: string;
};

export type SourceRun = {
  id: string;
  source_id: string;
  indicator: string;
  status: string;
  message: string;
  finding_count: number;
  created_at: string;
};

export type DueSourceRunSummary = {
  attempted: number;
  succeeded: number;
  failed: number;
  skipped: number;
  finding_count: number;
};

export type Alert = {
  id: string;
  finding_id: string;
  channel: string;
  destination: string;
  delivery_status: string;
  error_message?: string | null;
  sent_at?: string | null;
  created_at: string;
};

export type IngestionResult = {
  source_name: string;
  finding_count: number;
  normalized_at: string;
  preview_titles: string[];
  finding_ids: string[];
};

export type WatchlistItem = {
  id: string;
  asset_type: string;
  asset_value: string;
  label: string;
  notes: string;
  enabled: boolean;
  created_at: string;
};

export type SuppressionRule = {
  id: string;
  name: string;
  field_name: string;
  match_type: string;
  pattern: string;
  reason: string;
  enabled: boolean;
  created_at: string;
};

export type MonitoringProfile = {
  id: string;
  name: string;
  artifact_type: string;
  pattern: string;
  cadence_minutes: number;
  notes: string;
  enabled: boolean;
  created_at: string;
};

export type ActorArtifact = {
  type: string;
  value: string;
};

export type ActorProfile = {
  id: string;
  primary_type: string;
  primary_value: string;
  artifacts: ActorArtifact[];
  finding_count: number;
  finding_ids: string[];
  latest_seen_at: string;
};

export type Investigation = {
  id: string;
  title: string;
  target: string;
  hypothesis: string;
  notes: string;
  related_finding_ids: string[];
  status: string;
  created_at: string;
  updated_at: string;
};
