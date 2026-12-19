# CogniStream — Developer Flow-State & Cognitive Load Analytics

CogniStream is a developer-focused analytics platform for identifying engineering friction, uninterrupted coding sessions, interruptions, and context switching. It helps engineering managers improve developer experience and notification policies without treating commits, lines of code, or closed tickets as the primary measure of productivity.

> Flow state and cognitive load in this project are behavioral proxies derived from synthetic activity events. They are not clinical or psychological measurements.

## Current status

**Day 7 — React and Tremor.js scaffold (19 December 2026).** The repository contains deterministic mock APIs/extractors for all four sources, a daily Airflow TaskFlow DAG and raw-JSON writer, plus a Vite React dashboard shell using Tremor components. The dashboard renders clearly labelled synthetic fixture previews only; it makes no flow-state, cognitive-load, or productivity claim. The Week 1 checks include 65 passing Python tests and 5 passing frontend tests. Docker Compose configuration is valid, but the Docker daemon is unavailable locally, so no Airflow container or DAG run is claimed yet.

## Planned architecture

```text
Mock developer sources → Python extractors → Airflow daily runs → raw JSON
→ Polars normalization → ClickHouse event tables → SQL/Polars analytics
→ FastAPI aggregation API → React + Tremor.js dashboard
```

The mock sources model GitHub, Slack, VSCode Activity Watch, and Jira events using deterministic, anonymized synthetic data. GitHub emits commit, pull-request, and repository-activity events; Slack emits notification, message metadata, mention, and automated CI/CD-alert events; Activity Watch emits coding-session, idle, and application-switch events; and Jira emits ticket start, transition, and completion events. The Day 6 DAG writes each source as an atomic raw JSON envelope before any normalization. The local container runtime must be started before that scheduled path can execute.

## Planned technology stack

- Python for extraction and processing
- Apache Airflow for scheduled ingestion
- ClickHouse for time-series OLAP storage
- Polars and SQL for data transformation and analytics
- FastAPI for the aggregation API
- React and Tremor.js for the dashboard
- Docker Compose for a reproducible local environment

## Documentation

- [Project requirements](docs/PROJECT_REQUIREMENTS.md)
- [Target architecture](docs/ARCHITECTURE.md)
- [Day-wise roadmap](docs/DEVELOPMENT_ROADMAP.md)
- [Proposed data dictionary](docs/DATA_DICTIONARY.md)
- [Daily progress evidence](docs/DAILY_PROGRESS.md)
- [Requirements traceability](docs/REQUIREMENTS_TRACEABILITY.md)

## Foundation verification

The Day 2–3 tests use only the Python standard library:

```bash
python3 -m unittest discover -s tests -v
```

## Frontend scaffold

The Day 7 dashboard lives in `frontend/`. It uses pinned React 18, Vite, Tailwind CSS, and Tremor dependencies recorded in `frontend/package.json` and `frontend/package-lock.json`. It deliberately uses fixed, safe fixture counts to validate the page structure; it does not fetch raw records, call an API, or calculate any analytic result.

```bash
cd frontend
npm ci
npm run check
npm test
npm run build
npm run dev
```

The local development server binds to `127.0.0.1:5173`. Baseline supporting metrics are scheduled for Day 12 after ClickHouse storage and validated transformations exist.

See `AGENTS.md` before continuing the project in a future session. Do not commit `.env`, private API credentials, assignment letters, personal details, or real developer telemetry.
