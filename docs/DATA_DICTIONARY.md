# Proposed Data Dictionary

## Scope and status

This is the Day 2 proposal for a source-neutral normalized event contract. It is validated by `processing/event_contract.py`, but it is **not yet** a deployed ClickHouse schema or a completed transformation pipeline. Days 3–5 source extractors keep GitHub, Slack, VSCode Activity Watch, and Jira records in memory; the Day 6 raw writer persists source envelopes without mapping them here. The Week 2 schema may add audit columns and physical storage choices without weakening these privacy or timestamp rules.

## Normalized event contract

| Field | Logical type | Required | Rules and example |
| --- | --- | --- | --- |
| `event_id` | string | Yes | Stable, unique synthetic identifier, for example `evt-github-001`. It will support deduplication. |
| `developer_id` | string | Yes | Anonymized stable identifier, for example `dev_001`; never a name or email address. |
| `team_id` | string | Yes | Anonymized team identifier, for example `team_alpha`. |
| `source` | string enum | Yes | One of `github`, `slack`, `vscode_activitywatch`, or `jira`. |
| `event_type` | string | Yes | Source-specific safe activity label, for example `commit_created` or `notification_received`. |
| `event_timestamp` | ISO 8601 UTC timestamp string | Yes | Offset-aware input; validator canonicalizes to UTC `Z`, for example `2026-12-14T04:00:00Z`. Planned database representation: `DateTime64(3, 'UTC')`. |
| `duration_seconds` | non-negative number | No | Applies to events with duration, such as IDE sessions or idle periods. Omit when unavailable. |
| `project_id` | string | No | Anonymized project/repository/ticket grouping identifier, for example `proj_cognistream`. |
| `interruption_category` | string | No | Controlled categories will be finalized with the flow methodology; examples include `automated_ci_cd_alert`, `mention`, `meeting`, and `application_switch`. |
| `metadata` | JSON object | Yes | Safe source-specific context only, for example `{"repository": "synthetic-repository"}`. Must be JSON-serializable. |

The contract accepts no other top-level fields. This forces source-specific, safe details into `metadata` and prevents accidental inclusion of raw provider content. `metadata` must never contain source code, private message body, keystrokes, real names, emails, tokens, or credentials.

## Timestamp convention

- Event producers provide ISO 8601 timestamps with either an explicit numeric offset or `Z`.
- The validation boundary rejects timestamps without timezone information.
- The normalized value is UTC and ends with `Z`.
- Extraction time, ingestion time, and Airflow run time are separate audit concepts and will be introduced with the raw-storage and schema work; they must not replace source event time.

## Source-specific examples

| Source | Example event types | Safe metadata examples | Excluded data |
| --- | --- | --- | --- |
| GitHub | `commit_created`, `pull_request_opened`, `repository_activity` | synthetic repository alias, PR state, commit count | source diff, commit message body, real account identity |
| Slack | `notification_received`, `message_received`, `mention_received`, `ci_cd_alert_received` | channel class, alert class, synthetic notification ID | message text, private channel name, participant identities |
| VSCode Activity Watch | `coding_session`, `idle_started`, `application_switched` | application category, session marker | file paths, source code, keystrokes |
| Jira | `ticket_transitioned`, `ticket_started`, `ticket_completed` | synthetic ticket type, transition type | ticket description, real assignee identity |

## Raw payload separation

The Days 3–5 extractors validate source-shaped synthetic records in memory. Day 6 adds an atomic raw JSON envelope at `data/raw/<safe-run-id>/<source>.json`, including format version, source, synthetic marker, extraction time, event count, and source-shaped events. Normalization will read the stored records and emit the contract above. Raw payloads must not be embedded in `metadata`, and the dashboard/API must use aggregates rather than raw records. The raw writer is unit-tested; Airflow container execution is pending Docker daemon availability. Retention and rejected-record handling are scheduled for Day 11.

## Day 7 frontend-preview boundary

The Week 1 React/Tremor scaffold does not consume raw payloads, normalized events, or the proposed contract directly. Its `frontend/src/data/dashboardPreview.ts` contains four fixed, clearly labelled synthetic fixture counts (two records for each source) solely to verify dashboard rendering. Those values are not a production data model, a productivity metric, a flow measurement, or an API response. Normalized-event fields must remain the only basis for later calculated dashboard results after the scheduled transformation, storage, and API work.
