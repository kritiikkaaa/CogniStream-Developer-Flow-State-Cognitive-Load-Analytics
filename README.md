# CogniStream — Developer Flow-State & Cognitive Load Analytics

CogniStream is a developer-focused analytics platform for identifying engineering friction, uninterrupted coding sessions, interruptions, and context switching. It helps engineering managers improve developer experience and notification policies without treating commits, lines of code, or closed tickets as the primary measure of productivity.

> Flow state and cognitive load in this project are behavioral proxies derived from synthetic activity events. They are not clinical or psychological measurements.

## Current status

**Day 4 — mock Slack ingestion (16 December 2026).** The repository contains the Day 2 architecture and event-contract foundation plus deterministic, seed-configurable GitHub and Slack mock APIs, in-memory raw-event extractors, representative safe fixtures, and 32 passing tests. No Airflow DAG, raw-file output, ClickHouse deployment, transformation pipeline, API, or dashboard has been implemented yet.

## Planned architecture

```text
Mock developer sources → Python extractors → Airflow daily runs → raw JSON
→ Polars normalization → ClickHouse event tables → SQL/Polars analytics
→ FastAPI aggregation API → React + Tremor.js dashboard
```

The mock sources model GitHub, Slack, VSCode Activity Watch, and Jira events using deterministic, anonymized synthetic data. The Day 3 GitHub source emits commit, pull-request, and repository-activity events; the Day 4 Slack source emits notification, message metadata, mention, and automated CI/CD-alert events. Both remain in memory. Raw source JSON will remain separate from the normalized unified-event contract; scheduled raw-file output begins on Day 6.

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

See `AGENTS.md` before continuing the project in a future session. Do not commit `.env`, private API credentials, assignment letters, personal details, or real developer telemetry.
