import { FormEvent, useEffect, useState } from "react";
import { Panel } from "./components/Panel";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

type HealthResponse = {
  status: "ok" | "degraded";
  environment: string;
  checks: Record<string, { status: string; detail: string }>;
};

type VersionResponse = {
  version: string;
  commit_sha: string;
  api_versions: string[];
  configured_models: number;
};

type ModelSummary = {
  id: string;
  display_name: string;
  backend: string;
  version: string;
  description: string;
  enabled: boolean;
  default: boolean;
};

type ModelsResponse = {
  default_model_id: string | null;
  models: ModelSummary[];
};

type MetricsResponse = {
  http: { total_requests: number; error_count: number; avg_latency_ms: number };
  inference: {
    total_requests: number;
    total_errors: number;
    model_usage: Array<{ model_id: string; request_count: number; avg_latency_ms: number }>;
  };
};

type RecentRequestsResponse = {
  items: Array<{
    request_id: string;
    requested_at: string;
    model_id: string;
    model_version: string | null;
    status: "success" | "error";
    latency_ms: number | null;
    input_text: string;
    output: Record<string, unknown> | null;
    error_message: string | null;
  }>;
};

type PredictionResponse = {
  request_id: string;
  api_version: string;
  model_id: string;
  model_version: string;
  prediction: Record<string, unknown>;
  metrics: { latency_ms: number; served_at: string };
  trace?: Record<string, unknown>;
};

async function fetchJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    throw new Error(`Request failed for ${path}`);
  }
  return response.json() as Promise<T>;
}

export default function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [version, setVersion] = useState<VersionResponse | null>(null);
  const [models, setModels] = useState<ModelSummary[]>([]);
  const [metrics, setMetrics] = useState<MetricsResponse | null>(null);
  const [recentRequests, setRecentRequests] = useState<RecentRequestsResponse["items"]>([]);
  const [selectedModel, setSelectedModel] = useState("");
  const [inputText, setInputText] = useState("The API feels fast and reliable in staging.");
  const [responsePayload, setResponsePayload] = useState<PredictionResponse | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  async function loadDashboard() {
    const [healthData, versionData, modelsData, metricsData, recentData] = await Promise.all([
      fetchJson<HealthResponse>("/health"),
      fetchJson<VersionResponse>("/version"),
      fetchJson<ModelsResponse>("/models"),
      fetchJson<MetricsResponse>("/metrics"),
      fetchJson<RecentRequestsResponse>("/recent-requests?limit=8"),
    ]);

    setHealth(healthData);
    setVersion(versionData);
    setModels(modelsData.models);
    setMetrics(metricsData);
    setRecentRequests(recentData.items);

    if (!selectedModel) {
      setSelectedModel(modelsData.default_model_id ?? modelsData.models[0]?.id ?? "");
    }
  }

  useEffect(() => {
    loadDashboard().catch(() => setErrorMessage("Unable to reach the API service."));
    const timer = window.setInterval(() => {
      loadDashboard().catch(() => setErrorMessage("Unable to refresh the dashboard."));
    }, 10000);
    return () => window.clearInterval(timer);
  }, []);

  const selectedModelDetails = models.find((model) => model.id === selectedModel) ?? null;

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting(true);
    setErrorMessage(null);

    try {
      const response = await fetch(`${API_BASE}/api/v2/predict`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          model_id: selectedModel,
          input_text: inputText,
          metadata: {
            source: "internal-console",
          },
        }),
      });

      if (!response.ok) {
        const errorPayload = (await response.json()) as { message?: string };
        throw new Error(errorPayload.message ?? "Inference request failed.");
      }

      const payload = (await response.json()) as PredictionResponse;
      setResponsePayload(payload);
      await loadDashboard();
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : "Inference request failed.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="min-h-screen px-5 py-8 text-ink md:px-10">
      <div className="mx-auto max-w-7xl">
        <header className="mb-8 rounded-[32px] border border-black/5 bg-white/70 p-8 shadow-card backdrop-blur">
          <p className="mb-4 inline-flex rounded-full bg-accent px-3 py-1 font-mono text-xs uppercase tracking-[0.24em] text-white">
            Internal Console
          </p>
          <div className="grid gap-6 lg:grid-cols-[1.4fr_0.8fr]">
            <div>
              <h1 className="font-display text-4xl font-bold tracking-tight text-ink md:text-5xl">
                Model Deployment Playground
              </h1>
              <p className="mt-4 max-w-2xl text-base leading-7 text-slate">
                Local-first inference service starter kit with model registry wiring, versioned APIs, request history,
                and operational telemetry.
              </p>
            </div>
            <div className="grid gap-3 rounded-[28px] bg-ink p-5 text-paper">
              <div className="metric-tile border-white/10 bg-white/5">
                <p className="text-xs uppercase tracking-[0.24em] text-paper/70">Service Health</p>
                <p className="mt-2 font-display text-3xl">{health?.status ?? "..."}</p>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div className="metric-tile border-white/10 bg-white/5">
                  <p className="text-xs uppercase tracking-[0.2em] text-paper/70">Models</p>
                  <p className="mt-2 text-2xl font-semibold">{version?.configured_models ?? 0}</p>
                </div>
                <div className="metric-tile border-white/10 bg-white/5">
                  <p className="text-xs uppercase tracking-[0.2em] text-paper/70">HTTP Requests</p>
                  <p className="mt-2 text-2xl font-semibold">{metrics?.http.total_requests ?? 0}</p>
                </div>
              </div>
            </div>
          </div>
        </header>

        {errorMessage ? (
          <div className="mb-6 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            {errorMessage}
          </div>
        ) : null}

        <div className="grid gap-6 xl:grid-cols-[1.15fr_0.85fr]">
          <div className="grid gap-6">
            <Panel
              title="Inference Request"
              subtitle="Exercise the v2 prediction contract against any configured model."
              action={
                selectedModelDetails ? (
                  <span className="pill bg-moss/10 text-moss">
                    {selectedModelDetails.backend} / {selectedModelDetails.version}
                  </span>
                ) : null
              }
            >
              <form className="grid gap-4" onSubmit={handleSubmit}>
                <div>
                  <label className="field-label" htmlFor="model">
                    Model
                  </label>
                  <select
                    id="model"
                    className="text-input"
                    value={selectedModel}
                    onChange={(event) => setSelectedModel(event.target.value)}
                  >
                    {models.map((model) => (
                      <option key={model.id} value={model.id}>
                        {model.display_name} ({model.backend})
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="field-label" htmlFor="inputText">
                    Input
                  </label>
                  <textarea
                    id="inputText"
                    className="text-input min-h-40 resize-y"
                    value={inputText}
                    onChange={(event) => setInputText(event.target.value)}
                  />
                </div>
                {selectedModelDetails ? (
                  <div className="rounded-2xl bg-paper/80 p-4 text-sm text-slate">
                    <p className="font-semibold text-ink">{selectedModelDetails.display_name}</p>
                    <p className="mt-1">{selectedModelDetails.description}</p>
                  </div>
                ) : null}
                <button
                  type="submit"
                  disabled={submitting || !selectedModel}
                  className="rounded-2xl bg-accent px-5 py-3 font-semibold text-white transition hover:bg-[#c85c17] disabled:cursor-not-allowed disabled:bg-accent/40"
                >
                  {submitting ? "Running inference..." : "Send prediction request"}
                </button>
              </form>
            </Panel>

            <Panel title="Response Viewer" subtitle="Latest v2 response envelope and trace metadata.">
              <pre className="overflow-x-auto rounded-2xl bg-ink p-4 font-mono text-xs leading-6 text-paper">
                {JSON.stringify(responsePayload ?? { message: "Run a request to inspect the response." }, null, 2)}
              </pre>
            </Panel>
          </div>

          <div className="grid gap-6">
            <Panel title="Service Status" subtitle="Deployment metadata, probe output, and request counters.">
              <div className="grid gap-4">
                <div className="grid grid-cols-2 gap-3">
                  <div className="metric-tile">
                    <p className="text-xs uppercase tracking-[0.24em] text-slate/70">Version</p>
                    <p className="mt-2 font-display text-2xl">{version?.version ?? "..."}</p>
                  </div>
                  <div className="metric-tile">
                    <p className="text-xs uppercase tracking-[0.24em] text-slate/70">Errors</p>
                    <p className="mt-2 font-display text-2xl">{metrics?.inference.total_errors ?? 0}</p>
                  </div>
                  <div className="metric-tile">
                    <p className="text-xs uppercase tracking-[0.24em] text-slate/70">Inference Calls</p>
                    <p className="mt-2 font-display text-2xl">{metrics?.inference.total_requests ?? 0}</p>
                  </div>
                  <div className="metric-tile">
                    <p className="text-xs uppercase tracking-[0.24em] text-slate/70">Avg HTTP Latency</p>
                    <p className="mt-2 font-display text-2xl">{metrics?.http.avg_latency_ms?.toFixed(1) ?? "0.0"} ms</p>
                  </div>
                </div>
                <div className="rounded-2xl border border-black/5 bg-paper/70 p-4">
                  <p className="mb-3 text-xs uppercase tracking-[0.24em] text-slate/70">Health Checks</p>
                  <div className="grid gap-3">
                    {health
                      ? Object.entries(health.checks).map(([name, value]) => (
                          <div key={name} className="flex items-start justify-between gap-3">
                            <div>
                              <p className="font-semibold capitalize text-ink">{name}</p>
                              <p className="text-sm text-slate">{value.detail}</p>
                            </div>
                            <span
                              className={`pill ${value.status === "ok" ? "bg-moss/10 text-moss" : "bg-red-100 text-red-700"}`}
                            >
                              {value.status}
                            </span>
                          </div>
                        ))
                      : null}
                  </div>
                </div>
                <div className="rounded-2xl border border-black/5 bg-paper/70 p-4">
                  <p className="mb-3 text-xs uppercase tracking-[0.24em] text-slate/70">API Versions</p>
                  <div className="flex flex-wrap gap-2">
                    {version?.api_versions.map((apiVersion) => (
                      <span key={apiVersion} className="pill bg-accent/10 text-accent">
                        {apiVersion}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </Panel>

            <Panel title="Recent Requests" subtitle="Persisted in SQLite for local operational traceability.">
              <div className="grid gap-3">
                {recentRequests.length ? (
                  recentRequests.map((item) => (
                    <button
                      type="button"
                      key={item.request_id}
                      className="rounded-2xl border border-black/5 bg-paper/70 p-4 text-left transition hover:-translate-y-0.5 hover:bg-white"
                      onClick={() =>
                        setResponsePayload({
                          request_id: item.request_id,
                          api_version: "history",
                          model_id: item.model_id,
                          model_version: item.model_version ?? "unknown",
                          prediction: item.output ?? { error_message: item.error_message },
                          metrics: { latency_ms: item.latency_ms ?? 0, served_at: item.requested_at },
                        })
                      }
                    >
                      <div className="mb-2 flex items-center justify-between gap-3">
                        <p className="font-semibold text-ink">{item.model_id}</p>
                        <span className={`pill ${item.status === "success" ? "bg-moss/10 text-moss" : "bg-red-100 text-red-700"}`}>
                          {item.status}
                        </span>
                      </div>
                      <p className="text-sm text-slate">{item.input_text}</p>
                      <p className="mt-2 font-mono text-xs text-slate/80">
                        {new Date(item.requested_at).toLocaleString()} · {item.latency_ms?.toFixed(1) ?? "0.0"} ms
                      </p>
                    </button>
                  ))
                ) : (
                  <p className="rounded-2xl bg-paper/70 p-4 text-sm text-slate">No requests recorded yet.</p>
                )}
              </div>
            </Panel>
          </div>
        </div>
      </div>
    </main>
  );
}
