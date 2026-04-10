# darkintel

`darkintel` is a defensive threat-intelligence workbench for monitoring authorized exposure sources with a free-stack, no-paid-API baseline.

It is built for internal security teams who want a usable local platform for:

- ingesting lawful free-source intelligence
- tracking watchlist assets such as domains, emails, and keywords
- running curated free API lookups
- reviewing findings, alerts, and source activity in one UI

This project does not provide offensive tooling, exploit delivery, credential use, or unauthorized collection workflows.

## Screenshot

![Darkintel dashboard](docs/darkintel-dashboard.png)

## Manual

A full operator manual is included at [docs/manual.md](docs/manual.md).

## Current capabilities

- FastAPI backend with PostgreSQL in Docker and SQLite-friendly local models
- React frontend with dashboard, findings, alerts, watchlist, monitoring profiles, actors, investigations, suppression rules, ingestion, and source registry views
- Manual ingestion from pasted text, CSV, JSON, and uploaded files
- RSS and HTML ingestion endpoints
- Curated free API integrations:
  - AlienVault OTX
  - AbuseIPDB
  - URLHaus
  - ThreatFox
- Source run history with status, message, timestamp, and finding counts
- Source scheduling with default indicators, due-run execution, and source health tracking
- Watchlist matching that raises confidence and severity on asset hits
- Monitoring profiles that automatically seed the watchlist
- Dark-web and OSINT artifact extraction:
  - onion addresses
  - Telegram handles
  - Bitcoin wallets
  - PGP fingerprints
  - URLs, emails, domains, and IPv4 addresses
- Repeated-artifact correlation and actor-style aggregation
- Investigation workspaces with linked findings
- Suppression rules for recurring noise
- Persisted alert records for Slack and email workflows

## Stack

- Backend: FastAPI, SQLAlchemy, Pydantic
- Frontend: React, Vite, TypeScript
- Database: PostgreSQL in Docker, SQLite-friendly local defaults
- Cache/queue stub: Redis
- Local orchestration: Docker Compose

## Quick start

The intended entrypoint is the installed launcher:

```bash
darkintel
```

Useful commands:

```bash
darkintel status
darkintel logs
darkintel stop
darkintel restart
darkintel test
darkintel remote-info
```

When startup succeeds, the launcher prints local URLs and, when detectable, LAN URLs for testing from another device.

- frontend url: `http://127.0.0.1:5173`
- api docs url: `http://127.0.0.1:8000/docs`

## Local development

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Configuration

Copy the example file and adjust values as needed:

```bash
cp .env.example .env
```

Important settings:

- `DATABASE_URL`
- `REDIS_URL`
- `VITE_API_BASE_URL`
- `DARKINTEL_API_HOST`
- `DARKINTEL_API_PORT`
- `DARKINTEL_FRONTEND_HOST`
- `DARKINTEL_FRONTEND_PORT`
- `SLACK_WEBHOOK_URL`
- `SMTP_HOST`
- `SMTP_PORT`
- `SMTP_USERNAME`
- `SMTP_PASSWORD`
- `ALERT_EMAIL_FROM`
- `ALERT_EMAIL_TO`

Without Slack or SMTP settings, alert records are still created and stored, but delivery is marked as `skipped`.

For a stock local Docker setup, the frontend uses the Vite proxy and `VITE_API_BASE_URL` can stay blank.

## API surface

Core endpoints:

- `GET /healthz`
- `GET /api/v1/findings`
- `GET /api/v1/findings/summary`
- `GET /api/v1/findings/{finding_id}`
- `GET /api/v1/sources`
- `GET /api/v1/sources/presets`
- `POST /api/v1/sources`
- `PATCH /api/v1/sources/{source_id}`
- `DELETE /api/v1/sources/{source_id}`
- `POST /api/v1/sources/{source_id}/run`
- `GET /api/v1/sources/{source_id}/runs`
- `GET /api/v1/watchlist`
- `GET /api/v1/monitoring-profiles`
- `GET /api/v1/actors`
- `GET /api/v1/investigations`
- `GET /api/v1/suppression-rules`
- `POST /api/v1/ingestion/simulate`
- `POST /api/v1/ingestion/rss`
- `POST /api/v1/ingestion/html`
- `POST /api/v1/ingestion/upload`
- `GET /api/v1/alerts`
- `GET /api/v1/system/health`

## Verification

- backend test suite passes with `darkintel test`
- frontend production build passes in-container
- Swagger UI is available at `/docs`

## Recommended usage flow

1. Start the stack with `darkintel`.
2. Add tracked assets in `Watchlist` or `Profiles`.
3. Register curated free API sources in `Sources`.
4. Ingest analyst evidence or run source lookups.
5. Triage results in `Findings`.
6. Review repeated artifacts in `Actors`.
7. Organize casework in `Investigations`.
8. Reduce noise with `Suppression Rules`.

## Project layout

```text
darkintel/
  backend/
  docs/
  frontend/
  bin/
  docker-compose.yml
```

## Public release notes

- Example config values use reserved placeholder domains and credentials only.
- Local build artifacts such as `node_modules`, `dist`, `__pycache__`, and `.env` are ignored.
- The `darkintel` launcher resolves its project path dynamically and does not depend on a user-specific home directory.
