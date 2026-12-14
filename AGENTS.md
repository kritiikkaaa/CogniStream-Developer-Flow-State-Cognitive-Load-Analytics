# CogniStream Project Instructions

## Project context

CogniStream is an Infotact Solutions Data Analytics internship project that analyzes developer friction, uninterrupted coding sessions, interruptions, and context switching. It is scheduled from 14 December 2026 through 14 January 2027; progress tracking began on 13 December 2026.

Treat cognitive load and flow state as behavioral proxies only. Do not make clinical claims or present commits, lines of code, or ticket counts as the primary measure of productivity. The 40% flow-loss statement in the assignment is illustrative, never a result to hard-code.

## Required session start

Before any change, read this file plus:

- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/REQUIREMENTS_TRACEABILITY.md`
- `docs/DAILY_PROGRESS.md`

Then run:

```bash
pwd
git rev-parse --show-toplevel
git status
git remote -v
git branch --show-current
git log -5 --oneline
```

Only work when the repository root is the CogniStream folder, the branch is `main`, and `origin` is `https://github.com/kritiikkaaa/CogniStream-Developer-Flow-State-Cognitive-Load-Analytics.git`. Stop and report any mismatch. Preserve unrelated work. Never force-push, reset history, alter commit timestamps, or commit/push without explicit user action.

## Delivery cadence

Follow the day-by-day roadmap exactly. Do not combine future days or claim unimplemented work. Day 1 is the portal-confirmed README initialization. Today’s Day 2 scope is architecture, documentation, event-contract foundation, configuration, and tests only. Read the traceability status before selecting the next task.

Update `docs/DAILY_PROGRESS.md` and `docs/REQUIREMENTS_TRACEABILITY.md` with actual commands, evidence, limitations, and status after every development session. Weekly write-ups are created only on their scheduled days.

## Engineering rules

- Use Python, Apache Airflow, ClickHouse, Polars, SQL, FastAPI, React, and Tremor.js on their scheduled implementation days. Docker Compose must make the local stack reproducible when introduced.
- Use deterministic, configurable-seed synthetic data. Clearly label it as synthetic. Do not use real developer telemetry by default.
- Use anonymized developer and team identifiers. Never collect or store source code, private message content, keystrokes, credentials, assignment letters, or private documents.
- Preserve raw source JSON separately from normalized event records. Put source-specific safe attributes in `metadata`; do not add arbitrary top-level fields to the unified contract.
- Keep configuration in environment variables. Commit only `.env.example`, never `.env` or secrets.
- Add tests with each implementation. Run only tests actually available and report their actual output; do not claim unexecuted tests passed.
- Prefer small, modular, typed implementations with clear errors and documentation. Do not add a machine-learning model merely to create an evaluation metric.

## Documentation and review evidence

The final project needs source code, technical documentation, a report, presentation, evaluation evidence, a demonstration guide, four weekly write-ups, reproducible setup instructions, and requirements traceability. Record factual execution evidence for Airflow, ClickHouse, APIs, tests, and dashboard behavior as the relevant components are implemented.
