# Week 1 Write-up — CogniStream

**Period:** 13–19 December 2026  
**Intern:** Kritika, Data Associate L1 Intern  
**Project:** CogniStream — Developer Flow-State & Cognitive Load Analytics

## Week objective

Establish safe, deterministic mock ingestion for developer-activity sources; configure the first-stage Airflow orchestration; initialize the React and Tremor.js dashboard surface; and record verifiable evidence. The project treats flow state and cognitive load only as future behavioral proxies, not clinical measurements. This week does not draw conclusions about developer productivity.

## Completed work and evidence

| Day | Work completed | Verification recorded |
| --- | --- | --- |
| 1 — 13 Dec | Repository and initial README initialization. | Internship portal reports one qualifying README commit; remote history contains the corresponding 13 December update. |
| 2 — 14 Dec | Requirements/architecture documentation, data dictionary, traceability matrix, project safety instructions, proposed event-contract validator, and tests. | 7 contract tests passed. |
| 3 — 15 Dec | Deterministic mock GitHub API, privacy-aware in-memory extractor, safe fixture, and tests. | Cumulative suite: 20 tests passed. |
| 4 — 16 Dec | Deterministic mock Slack API/extractor with notifications, mentions, message metadata, and automated CI/CD alert scenarios. | Cumulative suite: 32 tests passed. |
| 5 — 17 Dec | Deterministic mock VSCode Activity Watch and Jira sources/extractors with coding, idle, application-category, and ticket-transition scenarios. | Cumulative suite: 56 tests passed. |
| 6 — 18 Dec | Docker Compose Airflow configuration, daily TaskFlow DAG, parallel raw-ingestion tasks, retry policy, manifest barrier, and atomic raw JSON writer. | 65 Python tests, fixture JSON validation, and Compose rendering passed. Docker runtime was unavailable. |
| 7 — 19 Dec | Vite React 18, Tailwind CSS, and Tremor.js dashboard scaffold with a clearly labelled static synthetic preview; Week 1 verification and this write-up. | 5 frontend tests, TypeScript check, Vite production build, and local server response passed. |

## What is implemented

- Four deterministic, configurable-seed, synthetic sources: GitHub, Slack, VSCode Activity Watch, and Jira.
- Provider-shaped raw-event validation that keeps source data in memory and rejects prohibited sensitive fields.
- A raw JSON writer that saves per-source envelopes separately from the proposed normalized event contract.
- Airflow code for one daily raw-ingestion DAG: four parallel source tasks with two retries, five-minute retry delay, exponential backoff, ten-minute task timeout, task logging, and a final manifest task.
- A React/Tremor dashboard shell that renders four source-readiness cards and a fixture-count component preview. Its values are fixed, source-safe fixture counts—not analytics, productivity scores, or cognitive/flow results.

## Verification summary

| Check | Actual result |
| --- | --- |
| Python unit suite | `python3 -m unittest discover -s tests -v` passed **65/65** tests. |
| Python compilation | `compileall` completed successfully for DAG, ingestion, processing, and tests. |
| Source fixtures | All four JSON fixtures passed `python3 -m json.tool`. |
| Airflow Compose syntax | `docker compose -f airflow/docker-compose.yaml config` completed successfully. |
| Frontend type checking | `npm run check` completed successfully. |
| Frontend tests | `npm run test` passed **5/5** tests. |
| Frontend production build | `npm run build` completed successfully with Vite 8.4.4. |
| Frontend local service | The temporary Vite server started at `127.0.0.1:5173`; a local request returned the CogniStream HTML title. The server was stopped after the check. |
| Dependency audit | `npm install` audited 185 packages and reported **0 vulnerabilities**. |
| Repository hygiene | `git diff --check` passed; review found no tracked PDFs, images, credentials, or other confidential-reference candidates. |

## Privacy and scope controls

- All source data is synthetic and reproducible from a configurable seed.
- Stable aliases replace developers and teams. The project does not collect source code, file paths, private message text, keystrokes, real names, email addresses, or credentials.
- The frontend uses only fixed fixture counts. It does not expose raw source payloads or make a psychological or productivity claim.
- The raw JSON layer remains separate from normalized records; normalization, data-quality handling, and ClickHouse loading are intentionally scheduled for Week 2.

## Limitations and risks

1. Docker Compose is installed and the Compose configuration validates, but the Docker daemon is unavailable at `unix:///Users/HP/.docker/run/docker.sock`. Consequently, no Airflow image pull, container startup, DAG parse, or DAG execution is claimed. Docker Desktop must be started before collecting runtime evidence.
2. The Week 1 dashboard is intentionally static. ClickHouse, Polars transformations, validated base metrics, API integration, loading/empty/error states, filters, and advanced visualizations are not implemented yet because they are scheduled for later days.
3. The Vite build reports a 996.69 kB JavaScript chunk after minification, largely from dashboard/chart dependencies. This is a non-blocking scaffold warning; bundle splitting and performance work belong to Day 26.
4. Installing the stable Tremor package emitted a deprecation warning for its transitive `recharts@2.15.4` dependency. `npm audit` reported 0 vulnerabilities. The dependency path should be reviewed when a maintained Tremor upgrade becomes appropriate; no unreviewed package substitution was made during Week 1.

## Week 2 plan

Day 8 begins ClickHouse deployment and database-connectivity verification. Subsequent Week 2 work will define the physical event schema, normalize and validate raw records with Polars, load data idempotently, and only then add baseline supporting metrics to the dashboard. Airflow runtime evidence remains a prerequisite to complete once Docker is available.
