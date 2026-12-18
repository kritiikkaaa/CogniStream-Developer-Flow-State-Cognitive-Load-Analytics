# Local Airflow Environment

This directory provides a Docker Compose development environment for the Day 6 raw-ingestion DAG. It uses Apache Airflow `3.4.1` inside Docker because the host Python `3.9.6` is not supported by that Airflow release.

The environment is intentionally for local development and demonstration, not production. It runs Airflow's `standalone` command, exposes the UI only on `127.0.0.1:8080`, mounts the project read-only for DAG imports, and grants write access only to `data/raw/` and `airflow/logs/`.

## Prerequisites

- Docker Desktop or Docker Engine with at least 4 GB of memory available to Docker.
- Docker Compose v2.14 or later.
- The repository root must remain available at `../` relative to this directory.

## Validate and start

From the repository root:

```bash
docker compose -f airflow/docker-compose.yaml config
docker compose -f airflow/docker-compose.yaml up
```

After the container is healthy, open `http://127.0.0.1:8080`, inspect `daily_developer_event_ingestion`, and trigger it manually for a local demonstration. Airflow prints the standalone credentials to its container logs; do not add them to `.env.example`, source code, fixtures, or Git.

The DAG runs four parallel source tasks (`github`, `slack`, `vscode_activitywatch`, and `jira`) followed by a raw-output manifest task. Each extraction task has two retries, a five-minute retry delay with exponential backoff, a ten-minute execution timeout, and task-log messages.

Raw files are written atomically to the ignored `data/raw/<safe-run-id>/<source>.json` path. The task does not normalize or load data; Polars and ClickHouse work begins on the scheduled Week 2 days.

To stop the development environment:

```bash
docker compose -f airflow/docker-compose.yaml down
```

For the official local-development and Docker guidance, see the Apache Airflow documentation:

- <https://airflow.apache.org/docs/apache-airflow/3.4.1/howto/docker-compose/>
- <https://airflow.apache.org/docs/apache-airflow/3.4.1/installation/prerequisites.html>
