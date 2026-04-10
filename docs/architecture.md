# Architecture Notes

## Ingestion Modes

- RSS / Atom
- HTML metadata scraping
- Manual CSV / JSON import
- Optional free API connectors

## Current API Ingestion Paths

- `POST /api/v1/ingestion/simulate` for pasted text, CSV, and JSON
- `POST /api/v1/ingestion/rss` for feed-backed collection
- `POST /api/v1/ingestion/html` for authorized public-page metadata collection
- `POST /api/v1/ingestion/upload` for uploaded text, CSV, and JSON evidence

## Alert Flow

- findings are created during ingestion
- each finding produces Slack and email alert records
- delivery is best-effort based on environment config
- alert state is queryable through `GET /api/v1/alerts`

## Initial Services

- `app.api`
- `app.collectors`
- `app.services.pipeline`
- `app.services.findings`
- `app.db.session`

## Next Backend Tasks

- add file upload and local evidence storage abstraction
- add Alembic migrations
- support PostgreSQL deployment through `DATABASE_URL`
- wire Slack and email notifiers
- add scheduled collectors
