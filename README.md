# Model Deployment Playground

Model Deployment Playground is a production-style, local-first AI inference starter kit built to demonstrate how models can be registered, versioned, exposed through APIs, monitored, and packaged for containerized deployment.

## What it demonstrates

- FastAPI service design with strong request and response contracts
- Versioned inference endpoints (`/predict`, `/api/v1/predict`, `/api/v2/predict`)
- Config-driven model registry with multiple backends
- Structured logging, clear error envelopes, health probes, and metrics placeholders
- SQLite-backed recent request history for local observability
- Docker and Docker Compose workflows for API and internal console services
- Optional Ollama integration for local model serving

## Architecture

```text
app/
  api/           FastAPI routes, dependency wiring, exception handlers
  config/        settings and structured logging
  inference/     backend implementations and orchestration
  monitoring/    middleware and in-memory telemetry
  persistence/   SQLite request history store
  registry/      model registry loader and model definitions
  schemas/       Pydantic request and response models
config/
  models.yaml    model registry configuration
ui/              React + Tailwind internal console
tests/           API tests
samples/         sample HTTP requests
```

## Included models

- `echo-v1`: deterministic smoke-test backend
- `sentiment-keyword-v1`: simple local classifier
- `ollama-llama3.2`: optional Ollama-backed generation route, disabled by default

## Local development

### Backend

```bash
python -m venv .venv
. .venv/Scripts/activate
pip install -e .[dev]
uvicorn app.main:app --reload
```

The API starts on `http://localhost:8000`.

### UI console

```bash
cd ui
npm install
npm run dev
```

The console starts on `http://localhost:5173` and targets `VITE_API_BASE_URL`, which defaults to `http://localhost:8000`.

## Docker

Copy `.env.example` to `.env` if you want to override defaults, then run:

```bash
docker compose up --build
```

Services:

- API: `http://localhost:8000`
- UI: `http://localhost:3000`
- Optional Ollama: `docker compose --profile ollama up --build`

## API surface

Core routes:

- `GET /health`
- `GET /version`
- `GET /models`
- `POST /predict`
- `GET /metrics`
- `GET /recent-requests`

Versioned routes:

- `GET /api/v1/health`
- `GET /api/v1/version`
- `GET /api/v1/models`
- `POST /api/v1/predict`
- `POST /api/v2/predict`

### Example inference request

```json
{
  "model_id": "sentiment-keyword-v1",
  "input_text": "The deployment looks fast and reliable.",
  "options": {},
  "metadata": {
    "source": "readme-example"
  }
}
```

## Observability

The project exposes two lightweight observability layers:

- In-memory metrics for total requests, error counts, average latency, and per-model usage
- SQLite request history for recent payload inspection and UI request replay

`/metrics` is intentionally a JSON telemetry placeholder so it can be swapped for Prometheus or OpenTelemetry later without changing the service boundaries.

## Model registry

Models are configured in [`config/models.yaml`](config/models.yaml). Each entry declares:

- `id`
- `display_name`
- `backend`
- `version`
- `enabled`
- `default`
- `parameters`

This keeps API routing separate from inference implementation and makes it easy to add new backends without changing request contracts.

## Testing

```bash
pytest
```

The tests cover health, model discovery, versioned prediction, structured errors, metrics accumulation, and request history behavior.
