"""Daily synthetic developer-event ingestion DAG.

This DAG orchestrates raw-event extraction only. It does not transform, load,
model, or analyze data; those responsibilities are scheduled for later days.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import logging
from typing import Any, Dict, List

from airflow.sdk import dag, get_current_context, task

from ingestion.raw_ingestion import (
    SUPPORTED_SOURCES,
    ingest_source_to_raw_json,
    summarize_raw_outputs,
)


DAG_ID = "daily_developer_event_ingestion"
LOGGER = logging.getLogger("airflow.task")
RETRY_DELAY = timedelta(minutes=5)


@dag(
    dag_id=DAG_ID,
    schedule="@daily",
    start_date=datetime(2026, 12, 18, tzinfo=timezone.utc),
    catchup=False,
    max_active_runs=1,
    tags=["cognistream", "synthetic", "raw-ingestion"],
)
def daily_developer_event_ingestion():
    """Extract all mock sources in parallel and record their raw-output manifest."""

    @task(
        retries=2,
        retry_delay=RETRY_DELAY,
        retry_exponential_backoff=True,
        execution_timeout=timedelta(minutes=10),
    )
    def extract_source(source: str) -> str:
        context = get_current_context()
        run_id = context["dag_run"].run_id
        LOGGER.info("Starting synthetic raw extraction for source=%s run_id=%s", source, run_id)
        return ingest_source_to_raw_json(source=source, run_id=run_id)

    @task(retries=1, retry_delay=RETRY_DELAY)
    def record_raw_ingestion(raw_paths: List[str]) -> Dict[str, Any]:
        context = get_current_context()
        summary = summarize_raw_outputs(raw_paths, context["dag_run"].run_id)
        LOGGER.info("Raw ingestion complete: %s", summary)
        return summary

    raw_paths = [
        extract_source.override(task_id=f"extract_{source}")(source)
        for source in SUPPORTED_SOURCES
    ]
    record_raw_ingestion(raw_paths)


daily_developer_event_ingestion()
