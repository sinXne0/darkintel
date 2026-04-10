# Darkintel Manual

`darkintel` is a defensive dark-web recon and OSINT workbench for lawful monitoring, correlation, and analyst casework.

It is designed for:

- solo analysts
- internal security teams
- brand exposure monitoring
- watchlist-driven investigation
- free-source and free-API enrichment

It is not designed for:

- exploitation
- unauthorized collection
- credential use
- forum impersonation
- illegal acquisition of data

## What Darkintel Does

Darkintel combines collection, triage, enrichment, and case management in one local product.

Core functions:

- ingest analyst evidence from text, CSV, JSON, and uploaded files
- collect lawful RSS and HTML metadata
- query curated free APIs
- track watchlist assets and monitoring profiles
- extract dark-web and OSINT artifacts from findings
- correlate repeated artifacts across findings
- group repeated artifacts into actor profiles
- suppress recurring noise
- manage findings, alerts, and investigations

## Main Screens

### Dashboard

The dashboard is the analyst landing page.

It shows:

- finding severity counts
- active versus suppressed findings
- recent findings
- alert activity
- source health
- scheduled and overdue source counts

Use it to answer:

- what changed recently
- which sources are failing
- what needs triage now

### Findings

The findings queue is the core triage workspace.

Each finding includes:

- title
- severity
- confidence
- source
- affected asset
- status
- summary
- recommended action
- observables
- correlations
- tags

Statuses:

- `new`
- `triage`
- `investigating`
- `resolved`
- `suppressed`

Use findings to:

- review new evidence
- update status
- add analyst notes
- inspect extracted observables
- pivot on repeated artifacts
- link findings into investigations

### Sources

The sources page manages the collection surface.

Supported curated free APIs:

- AlienVault OTX
- AbuseIPDB
- URLHaus
- ThreatFox

Source management supports:

- add approved API presets
- enable or disable sources
- delete sources
- set a default indicator
- set schedule cadence in minutes
- run one source manually
- run all due sources
- review recent run history
- inspect success and failure timestamps

### Watchlist

The watchlist tracks assets you care about.

Typical watchlist values:

- domains
- email addresses
- keywords
- handles
- brand names

When ingested content matches a watchlist item, Darkintel:

- raises confidence
- upgrades severity to at least `high`
- tags the finding
- sets the affected asset to the tracked value

### Monitoring Profiles

Monitoring profiles are reusable saved tracking rules.

Supported artifact types include:

- keyword
- domain
- email
- telegram
- bitcoin wallet
- PGP fingerprint
- onion

Profiles are useful when you want a formal target list instead of adding raw watchlist entries by hand.

Each profile stores:

- name
- artifact type
- pattern
- cadence
- notes
- enabled state

Profiles also seed the watchlist automatically.

### Actors

The actors page aggregates repeated actor-facing artifacts found across findings.

Artifacts currently grouped into actor profiles:

- onion addresses
- Telegram handles
- Bitcoin wallets
- PGP fingerprints

Use actor profiles to spot repeated infrastructure or operator artifacts appearing across multiple findings.

### Investigations

Investigations are the solo-analyst casework layer.

Each investigation stores:

- title
- target
- hypothesis
- notes
- status
- related finding IDs

Use investigations to:

- organize a case around a target
- record analytical hypotheses
- keep working notes
- attach linked findings

You can link findings directly from the findings detail pane or add finding IDs in the investigations page.

### Suppression Rules

Suppression rules reduce noise.

Rules can match on:

- source name
- title
- content
- affected asset

Match modes:

- `contains`
- `equals`

When a rule matches, Darkintel:

- marks the finding `suppressed`
- adds suppression tags
- records an analyst note
- skips alert delivery

Use suppression only for predictable false positives or low-value noise.

### Alerts

Alerts are generated from new findings unless suppression prevents delivery.

Channels:

- Slack webhook
- SMTP email
- stored alert records even when delivery is skipped

This means alerting remains auditable even without outbound integrations configured.

## Analyst Workflow

### Basic Triage Flow

1. Open `Dashboard` to review current activity.
2. Move to `Findings`.
3. Filter by severity or status.
4. Open a finding and review:
   - summary
   - observables
   - correlations
   - recommended action
5. Add an analyst note.
6. Change status to `triage` or `investigating`.
7. Link the finding to an investigation if it belongs to a larger case.

### Dark-Web Artifact Review

Darkintel extracts the following observables from ingested text:

- emails
- URLs
- domains
- IPv4 addresses
- onion addresses
- Telegram handles
- Bitcoin wallets
- PGP fingerprints

Recommended approach:

1. ingest source content
2. inspect extracted observables in the finding detail
3. review the correlation section
4. open `Actors` to see repeated artifacts grouped
5. attach relevant findings to an investigation

### Source Monitoring Workflow

1. Open `Sources`.
2. Add a curated free API source.
3. Set its default indicator.
4. Set `schedule_minutes`.
5. Save the schedule.
6. Run the source manually once.
7. Review `Recent runs`.
8. Use `Run Due Sources` to process all due sources.

### Noise Reduction Workflow

1. Identify repeat false positives in `Findings`.
2. Open `Suppression Rules`.
3. Add a rule based on stable content or asset values.
4. Re-ingest matching content.
5. Confirm the result is automatically suppressed.

## Setup

### Docker

From the project root:

```bash
darkintel
```

Useful commands:

```bash
darkintel status
darkintel logs
darkintel restart
darkintel stop
darkintel test
darkintel remote-info
```

### Local Development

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

Copy the example file:

```bash
cp .env.example .env
```

Common settings:

- `DATABASE_URL`
- `REDIS_URL`
- `SLACK_WEBHOOK_URL`
- `SMTP_HOST`
- `SMTP_PORT`
- `SMTP_USERNAME`
- `SMTP_PASSWORD`
- `ALERT_EMAIL_FROM`
- `ALERT_EMAIL_TO`

Launcher overrides:

- `DARKINTEL_API_HOST`
- `DARKINTEL_API_PORT`
- `DARKINTEL_FRONTEND_HOST`
- `DARKINTEL_FRONTEND_PORT`

## API Reference

Swagger UI remains useful and is part of the product.

Use it for:

- endpoint discovery
- request and response shapes
- integration testing
- external automation development

Default path:

```text
/docs
```

Key API groups:

- findings
- sources
- ingestion
- watchlist
- monitoring profiles
- actors
- investigations
- suppression rules
- alerts
- system

## Troubleshooting

### The API does not come up

Check:

```bash
darkintel logs
```

Common causes:

- stale database volume after credential changes
- missing container health
- container startup errors

If you changed database credentials in Compose, reset the local volume:

```bash
docker compose -f docker-compose.yml down -v
darkintel
```

### Frontend loads but data is empty

Verify:

- sources are seeded
- findings exist
- the API is healthy

Use:

```bash
darkintel test
```

and:

```bash
darkintel remote-info
```

### Alerts are marked skipped

That is expected when Slack or SMTP settings are not configured.

Darkintel still records the alert event even when delivery is skipped.

## Public Sharing Notes

The public repo is intentionally sanitized:

- no user-specific home-directory paths
- no private tokens or secrets
- placeholder-only example credentials
- ignored local build artifacts and `.env`

## Recommended Next Steps

If you are deploying Darkintel for real use, the next upgrades should be:

- authentication and user roles
- exportable reports
- scheduled background workers
- evidence snapshots and attachments
- reverse proxy plus TLS for multi-user deployment
