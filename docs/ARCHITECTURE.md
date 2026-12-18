# Target Architecture

## Status

This is the **target design**, not a claim that the platform is operational. On Day 6, the repository includes deterministic mock sources, in-memory extractors, a daily Airflow DAG, Docker Compose configuration, and raw-event persistence code. Docker Compose validates successfully, but the local Docker daemon is unavailable, so Airflow containers and a DAG run remain unverified. ClickHouse, Polars processing, FastAPI, React, and Tremor.js remain scheduled for later days.

## Data flow

```mermaid
flowchart LR
    GH[Mock GitHub events]
    SL[Mock Slack events]
    IDE[Mock VSCode Activity Watch events]
    JIRA[Mock Jira events]

    GH --> EX[Python source extractors]
    SL --> EX
    IDE --> EX
    JIRA --> EX

    EX --> AF[Apache Airflow daily ingestion DAG]
    AF --> RAW[Immutable raw JSON storage]
    RAW --> PL[Polars cleaning and normalization]
    PL --> CH[(ClickHouse unified event tables)]
    CH --> AN[SQL and Polars analytical layer]
    AN --> API[FastAPI aggregated analytics API]
    API --> UI[React + Tremor.js dashboard]

    AF -. task logs and retries .-> OBS[Pipeline logs and execution evidence]
    PL -. validation failures .-> REJ[Rejected-record output]
```

## Component responsibilities

| Component | Responsibility | Scheduled implementation |
| --- | --- | --- |
| Mock APIs | Generate reproducible, anonymized source-shaped events and realistic interruption scenarios. GitHub, Slack, VSCode Activity Watch, and Jira mock-source coverage is implemented. | Days 3–5 complete |
| Python extractors | Read mock provider payloads safely. All four source extractors validate in-memory raw event shape and privacy constraints; raw JSON output is deferred. | Days 3–5 complete; raw output: Day 6 |
| Apache Airflow | Orchestrate daily extraction with parallel source tasks, retries, task logs, and a final raw-output manifest task. | Day 6 configuration and static validation complete; container runtime blocked; Day 13 integration planned |
| Raw JSON storage | Atomically retain source-faithful, synthetic payload envelopes separately for replay and debugging. | Day 6 writer/unit tests complete; Airflow-run output blocked pending Docker daemon |
| Polars | Validate, clean, deduplicate, normalize timestamps, sessionize activity, and calculate selected analytics. | Days 10 and 16 |
| ClickHouse | Store and query high-volume timestamped normalized events using a partitioning and ordering strategy designed on Day 9. | Days 8–13 |
| SQL analytics | Provide reproducible developer/team aggregates, flow blocks, interruption attribution, and context-switch calculations. | Days 12 and 17–19 |
| FastAPI | Provide authenticated/configured, aggregated, validated, error-safe data endpoints without exposing raw private data. | Days 22–24 |
| React + Tremor.js | Present metrics, timelines, breakdowns, filters, states, and evidence-derived findings. | Days 7, 12, and 20–26 |

## Event boundaries

1. A source adapter emits a raw, source-specific synthetic payload. Days 3–5 implement this boundary for GitHub, Slack, VSCode Activity Watch, and Jira.
2. The Day 6 raw writer stores each source independently with source, extraction time, and sanitized run identifier. Its temporary-directory tests pass; container-run output awaits Docker runtime availability.
3. The transformer maps privacy-safe data to the unified event contract defined in `DATA_DICTIONARY.md`.
4. The contract validator rejects invalid, naïve-timezone, or unexpected top-level records. Rejections will be handled and retained separately on Day 11.
5. Valid normalized events are loaded idempotently into ClickHouse.
6. The analytical layer returns aggregates and documented proxies, never raw source content, to FastAPI and the dashboard.

## Data and privacy design

- All initial data is synthetic; source identifiers use stable aliases such as `dev_001` and `team_alpha`.
- Raw payloads are separate from normalized records. They are not copied into the normalized contract.
- `metadata` is limited to safe, source-specific attributes. It must not contain source code, private message text, keystrokes, credentials, or direct personal identifiers.
- Timestamps are exchanged as offset-aware ISO 8601 strings and normalized to UTC (`Z`). The Week 2 physical database mapping will use an explicit UTC time type.
- Event identifiers will be deterministic and used later for deduplication/idempotent loading.
- Secrets are injected through environment variables. `.env.example` contains placeholders only.

## Local-environment direction

Docker Compose is the intended reproducibility boundary once Airflow, ClickHouse, backend, and frontend services are introduced. Day 2 intentionally does not deploy service containers or install the complete future stack. Version compatibility and container configuration must be recorded when those components are implemented.
