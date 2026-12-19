# Requirements Traceability Matrix

Status values are deliberately conservative: **planned** means no implementation exists; **foundation implemented — verification pending** means a Day 2 artefact exists but its final check is still pending in this session; **documented** means a requirement has been captured but not operationally delivered.

| ID | Official requirement | Planned day(s) | Planned implementation files | Verification evidence | Current status |
| --- | --- | --- | --- | --- | --- |
| RT-01 | Analyze developer friction, focused work, interruptions, and context switching. | 2, 12, 15–21 | `docs/PROJECT_REQUIREMENTS.md`, `analytics/`, `frontend/` | Document review; deterministic analytics tests; dashboard evidence | Documented; analytics planned |
| RT-02 | Do not treat output metrics as primary productivity metrics. | 2, 12, 20 | Requirements docs; dashboard metric copy | UI review and test fixtures | Documented; implementation planned |
| RT-03 | Describe flow/cognitive load as behavioral proxies, not clinical measures. | 2, 15, 29–30 | Requirements, methodology, report | Documentation review | Documented |
| RT-04 | Treat the 40% use case as illustrative; calculate findings from data. | 2, 19, 30 | Methodology, analytics tests, report | Deterministic computed results | Documented; calculation planned |
| RT-05 | Provide deterministic mock GitHub events. | 3 | `ingestion/mock_apis/github.py`, `ingestion/extractors/github.py`, `data/fixtures/github_events.json`, GitHub tests | 13 passing mock/extractor/fixture tests | Day 3 implemented and verified |
| RT-06 | Provide deterministic mock Slack notifications, messages, mentions, and CI/CD alerts. | 4 | `ingestion/mock_apis/slack.py`, `ingestion/extractors/slack.py`, `data/fixtures/slack_events.json`, Slack tests | 12 passing mock/extractor/fixture tests | Day 4 implemented and verified |
| RT-07 | Provide deterministic mock VSCode Activity Watch sessions, idle time, and app switches. | 5 | `ingestion/mock_apis/activitywatch.py`, `ingestion/extractors/activitywatch.py`, Activity Watch fixture/tests | 12 passing mock/extractor/fixture tests | Day 5 implemented and verified |
| RT-08 | Include Jira ticket activity as an additional source. | 5 | `ingestion/mock_apis/jira.py`, `ingestion/extractors/jira.py`, Jira fixture/tests | 12 passing mock/extractor/fixture tests | Day 5 implemented and verified |
| RT-09 | Use configurable seeds and realistic synthetic activity scenarios. | 2, 3–5 | `.env.example`, mock-source helper, all source fixtures | Same-seed and environment-seed tests | All four source seed behaviors verified |
| RT-10 | Use anonymized identifiers and exclude code, private messages, keystrokes, and unnecessary personal data. | 2, ongoing | `AGENTS.md`, data dictionary, validators, source fixtures | Contract/privacy tests and fixture review | All four source privacy boundaries verified; ongoing |
| RT-11 | Use Python for extraction and processing. | 2–5, 10, 16 | `pyproject.toml`, ingestion/processing modules | Unit tests and command evidence | All Week 1 source/extractor modules verified; processing planned |
| RT-12 | Use Apache Airflow for scheduled orchestration. | 6, 13 | `airflow/dags/daily_ingestion.py`, `airflow/docker-compose.yaml` | 3 static DAG tests; Compose rendering; later runtime task logs | Day 6 configuration verified; runtime blocked by unavailable Docker daemon |
| RT-13 | Use ClickHouse for columnar/time-series event storage. | 8–13, 17 | `database/clickhouse/`, SQL files, Docker configuration | Connectivity, schema, load, query evidence | Planned |
| RT-14 | Use Polars for cleaning, normalization, and flow calculations. | 10, 16 | `processing/` | Transformation/sessionization tests | Planned |
| RT-15 | Use SQL for analytical queries. | 12, 17–19 | `analytics/sql/` | Query outputs and performance measurements | Planned |
| RT-16 | Use React and Tremor.js for dashboard visualizations. | 7, 12, 20, 25–26 | `frontend/` | 5 frontend unit/render tests; TypeScript check; Vite production build; local-server response | Day 7 static synthetic-preview shell verified; validated metrics, interactive states, and API integration remain planned |
| RT-17 | Use FastAPI as the aggregated analytics layer. | 22–25 | `backend/` | Endpoint, validation, security, and integration tests | Planned |
| RT-18 | Use Docker/Compose for reproducible local services where appropriate. | 6, 8, 22, 32 | `airflow/docker-compose.yaml`, `airflow/README.md` | Compose rendering; later container startup evidence | Airflow Compose configuration verified; Docker daemon unavailable |
| RT-19 | Preserve raw source JSON separate from normalized events. | 2, 6, 10 | Raw writer, architecture/dictionary, source extractors, `data/raw/`, processing modules | 6 raw-ingestion tests; later Airflow-run/normalization tests | Atomic raw writer verified; container-run persistence pending Docker daemon |
| RT-20 | Define a unified event contract with IDs, source/type/time, duration, project, interruption, and metadata. | 2, 9 | `processing/event_contract.py`, `docs/DATA_DICTIONARY.md` | 7 passing contract tests | Day 2 contract verified; physical schema planned |
| RT-21 | Schedule daily extraction, with dependencies, retries, logging, and raw output. | 6 | `airflow/dags/daily_ingestion.py`, `ingestion/raw_ingestion.py` | Static DAG tests, raw-writer tests, later successful DAG run/logs | Day 6 code/static validation verified; runtime blocked by unavailable Docker daemon |
| RT-22 | Deploy ClickHouse, model event schema, use timestamp/partition/order strategy, and verify connectivity. | 8–9 | `database/clickhouse/` | Database connectivity and schema/query tests | Planned |
| RT-23 | Clean, deduplicate, convert timestamps, validate quality, reject invalid data, and load idempotently. | 10–11 | `processing/`, database loader, tests | Data-quality report and idempotency tests | Planned |
| RT-24 | Show baseline supporting metrics such as commits and IDE hours. | 12 | `analytics/`, `frontend/` | Validated mock-data cards | Planned |
| RT-25 | Identify uninterrupted flow blocks of at least 90 minutes using documented rules. | 15–16 | Flow methodology, Polars module, tests | Deterministic scenario tests | Planned |
| RT-26 | Attribute interruptions and analyze context switching. | 18 | `analytics/`, `processing/`, `frontend/` | Attribution and edge-case tests | Planned |
| RT-27 | Calculate a transparent Context-Switching Tax. | 19 | Metric methodology, SQL/Polars, tests | Formula/edge-case validation | Planned |
| RT-28 | Build friction charts, activity timeline, interruption breakdowns, and filters. | 20, 25–26 | `frontend/` | Visual/component and integration evidence | Planned |
| RT-29 | Serve ClickHouse aggregates securely; validate input, restrict CORS, handle errors. | 23–24 | `backend/` | API/security/error tests | Planned |
| RT-30 | Integrate API with dashboard and provide loading, empty, and error states. | 25 | `frontend/`, `backend/` | End-to-end UI/API tests | Planned |
| RT-31 | Optimize and measure query/API performance and test end to end. | 13, 26–27 | SQL/API tests, evidence docs | Measured performance and E2E results | Planned |
| RT-32 | Maintain original, modular, typed, documented code with tests and no unverified claims. | 2–33 | Entire repository; `AGENTS.md` | Code review, 65 Python tests, 5 frontend tests, type/build checks, progress log | Day 2–7 code verified; ongoing |
| RT-33 | Maintain secure configuration and never commit credentials or confidential internship material. | 2–33 | `.gitignore`, `.env.example`, `AGENTS.md`, `frontend/package-lock.json` | Ignore-rule verification, `npm audit`, and repository review | Day 7 review found no tracked reference PDFs, images, credentials, or secrets; ongoing |
| RT-34 | Maintain daily evidence and four weekly write-ups. | 2, 7, 14, 21, 28 | `docs/DAILY_PROGRESS.md`, `docs/weekly/` | Completed logs/write-ups | Day 2–7 evidence complete; Week 1 write-up prepared |
| RT-35 | Meet the mid-review’s 10 distinct meaningful commit days and Week 1–2 write-ups without fabricating history. | 1–14 | Daily evidence, weekly docs | Portal and Git history | Day 1 portal-confirmed; future days planned |
| RT-36 | Deliver source, documentation, report, PPT, evaluation evidence, demo, weekly write-ups, setup guide, and traceability. | 29–33 | `docs/`, report, presentation, demo guide | Final delivery checklist | Planned |
| RT-37 | Do not add unnecessary machine learning; evaluate analytical correctness and platform quality instead. | 2, 27, 30 | Methodology, testing/report docs | Final review of architecture/evidence | Documented |

## Day 2 verification note

Final Day 2 checks must update only the statuses backed by actual results. No future-day requirement may be marked complete because a design document exists.
