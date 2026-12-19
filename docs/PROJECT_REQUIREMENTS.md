# Project Requirements

## Reference review

This document records the CogniStream requirements extracted on 14 December 2026 from:

1. `Kritika-Project-Assignment.pdf` (3 pages).
2. The supplied `PROJECT.pdf` (2 pages), limited to **Project 2 — CogniStream**. Material for the other projects is excluded.
3. The supplied internship progress-dashboard screenshot.

The requested name `PROJECT(1).pdf` was not present at the supplied Downloads location; `PROJECT.pdf` was available and reviewed instead. The assignment PDFs are confidential references and must never be committed to this repository.

## Objective and scope

Build a developer-focused analytics platform that measures engineering friction, uninterrupted coding activity, interruptions, and context switching. The intended audience is engineering management, who should be able to understand when focused coding is interrupted and which interruption categories may be associated with reduced focused work.

The platform may show commits and ticket activity as supporting context, but must not represent them as the primary productivity measure. The project’s use-case statement about a 40% loss of peak flow is an example only; all findings must be calculated from the available synthetic dataset. “Flow state” and “cognitive load” are behavioral proxies, not clinically validated measures.

## Functional requirements

| Area | Requirement |
| --- | --- |
| Event sources | Create deterministic, configurable-seed mock event sources for GitHub, Slack, VSCode Activity Watch, and Jira. Week 1 prioritizes GitHub, Slack, and IDE sources; Jira is an additional key-module source. |
| Source coverage | Model commits, pull requests, repository activity, notifications, messages/mentions, automated CI/CD alerts, IDE sessions, coding activity, idle periods, application switches, and ticket transitions as appropriate. |
| Ingestion | Use Python extractors and Apache Airflow daily scheduling. Preserve raw JSON separately from normalized records. |
| Modeling | Use Polars to clean and normalize event payloads, then store unified time-series events in ClickHouse. |
| Analytics | Use SQL and Polars for baseline metrics, 90+ minute uninterrupted flow-block detection, interruption attribution, context switching, and a transparent Context-Switching Tax. |
| API | Use FastAPI to provide secure, aggregated ClickHouse analytics to the frontend. |
| Dashboard | Use React and Tremor.js for developer-centric interactive cards, timelines, breakdowns, charts, filters, and appropriate loading/empty/error states. |
| Reproducibility | Use Docker and Docker Compose where appropriate, document compatible versions, and provide repeatable setup and test instructions. |

## Privacy, security, and synthetic-data requirements

- Use anonymized developer identifiers.
- Do not collect source code, private message content, keystrokes, credentials, or unnecessary personal data.
- Clearly distinguish synthetic data from real API data.
- Store secrets only through environment configuration; commit placeholders in `.env.example` only.
- Do not commit assignment letters, personal details, confidential documents, or generated dependency folders.
- Add appropriate API validation, access controls, CORS restrictions, and error handling during the scheduled backend work.

## Official milestones

| Period | Data engineering focus | Frontend/API focus | Review evidence |
| --- | --- | --- | --- |
| Week 1 (13–19 Dec) | Mock GitHub, Slack, IDE ingestion; Airflow scheduling | React initialization and Tremor.js configuration | Valid extraction pipeline and frontend scaffold |
| Week 2 (20–26 Dec) | ClickHouse deployment, schema, Polars cleanup/loading, validation | Base metric cards | DAG execution, time-series schema/query validation, Tremor rendering; Week 1–2 write-ups |
| Week 3 (27 Dec–2 Jan) | Flow blocks, advanced SQL/Polars, interruption and context-switch analysis | Friction and activity visualizations | Deterministic analytical validation; Week 3 write-up |
| Week 4 (3–9 Jan) | FastAPI and secure ClickHouse aggregation | API integration, refinement, performance, end-to-end testing | Week 4 write-up and integration evidence |
| Final period (10–14 Jan) | Documentation, report, evaluation, presentation, demonstration, QA | Final delivery preparation | Reproducible final submission |

## Progress and delivery constraints

- The dashboard shows Day 1 as the one qualifying commit day. Its commit threshold is at least 50 changed characters.
- Weeks 1 and 2 require commits on 10 distinct days for the mid-review and two weekly write-ups.
- Make meaningful work only on the current assigned day; do not backdate, fabricate, or bundle future-day work.
- Do not automatically commit or push. Provide commands for user review at the end of each daily session.
- The final-review commit and write-up rules are not yet known. Do not invent them; prepare four weekly write-ups as requested.

## Final deliverables

1. Complete source code.
2. Technical documentation and setup instructions.
3. Final project report.
4. Professional presentation.
5. Evaluation evidence for analytical correctness, data quality, pipeline reliability, query/API performance, and dashboard behavior, where applicable.
6. Final demonstration and demonstration guide.
7. Four weekly progress write-ups.
8. Requirements traceability and testing evidence.

## Assumptions and open decisions

| Item | Day 2 decision or assumption | Resolution day |
| --- | --- | --- |
| Data access | No real provider APIs will be called by default. Days 3–5 deliver synthetic GitHub, Slack, VSCode Activity Watch, and Jira metadata; no real provider data is collected. | Days 3–5 |
| Event contract | The proposed contract is source-neutral and UTC-normalized. The physical ClickHouse schema remains a Week 2 decision. | Day 9 |
| Flow rules | A 90-minute threshold is required, but exact idle/session/interruption rules must be documented before calculations. | Day 15 |
| Context-Switching Tax | Its formula is not specified by the brief and will be transparent, documented, and edge-case tested rather than inferred from the 40% example. | Day 19 |
| Runtime versions | Apache Airflow 3.4.1 requires Python 3.11+; host Python 3.9.6 is therefore not used. Day 6 provides a Docker Compose runtime with the official Airflow image, but the local Docker daemon is unavailable and must be started before runtime validation. | Day 6 follow-up |
| Frontend versions | Day 7 pins React 18.3.1 because the stable `@tremor/react` 3.18.7 peer requirement is React 18. The Vite/Tailwind/TypeScript toolchain and exact transitive versions are committed in `frontend/package-lock.json`. | Day 7 complete; upgrades reviewed when needed |
| Dashboard screenshot | The supplied screenshot was reviewed as progress evidence; no local screenshot asset is stored in this repository. | N/A |
