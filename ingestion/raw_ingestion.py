"""Raw synthetic-event extraction and atomic JSON persistence for Airflow tasks."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import logging
import os
from pathlib import Path
import re
from typing import Any, Dict, Iterable, List, Mapping, Optional, Tuple, Type

from ingestion.extractors.activitywatch import ActivityWatchExtractor
from ingestion.extractors.github import GitHubExtractor
from ingestion.extractors.jira import JiraExtractor
from ingestion.extractors.slack import SlackExtractor
from ingestion.mock_apis.activitywatch import MockActivityWatchAPI
from ingestion.mock_apis.github import MockGitHubAPI
from ingestion.mock_apis.jira import MockJiraAPI
from ingestion.mock_apis.slack import MockSlackAPI


LOGGER = logging.getLogger(__name__)
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RAW_OUTPUT_ROOT = PROJECT_ROOT / "data" / "raw"
DEFAULT_DEVELOPER_ID = "dev_001"
DEFAULT_TEAM_ID = "team_alpha"
DEFAULT_PROJECT_ID = "proj_cognistream"

_SOURCE_ADAPTERS: Mapping[str, Tuple[Type[Any], Type[Any]]] = {
    "github": (MockGitHubAPI, GitHubExtractor),
    "slack": (MockSlackAPI, SlackExtractor),
    "vscode_activitywatch": (MockActivityWatchAPI, ActivityWatchExtractor),
    "jira": (MockJiraAPI, JiraExtractor),
}
SUPPORTED_SOURCES = tuple(_SOURCE_ADAPTERS)


class RawIngestionError(ValueError):
    """Raised when raw synthetic-event extraction or storage is invalid."""


def extract_raw_events(source: str, seed: Optional[int] = None) -> List[Dict[str, Any]]:
    """Extract a single source's validated synthetic raw events in memory."""
    mock_api_class, extractor_class = _source_adapter(source)
    mock_api = mock_api_class(seed=seed)
    extractor = extractor_class(mock_api)
    events = extractor.extract(
        DEFAULT_DEVELOPER_ID,
        DEFAULT_TEAM_ID,
        DEFAULT_PROJECT_ID,
    )
    LOGGER.info("Extracted %s synthetic events from %s", len(events), source)
    return events


def ingest_source_to_raw_json(
    source: str,
    run_id: str,
    output_root: Optional[Path] = None,
    seed: Optional[int] = None,
) -> str:
    """Extract one source and atomically persist its raw JSON envelope.

    This is the Day 6 raw-storage boundary. It deliberately retains source-shaped
    synthetic events; no normalization, deduplication, or analytical calculation
    occurs here.
    """
    events = extract_raw_events(source, seed=seed)
    output_path = write_raw_event_batch(
        source=source,
        events=events,
        run_id=run_id,
        output_root=output_root,
    )
    return str(output_path)


def write_raw_event_batch(
    source: str,
    events: Iterable[Mapping[str, Any]],
    run_id: str,
    output_root: Optional[Path] = None,
    extracted_at: Optional[datetime] = None,
) -> Path:
    """Write an immutable source batch as one JSON file using atomic replacement.

    Args:
        source: Supported source identifier.
        events: Source-shaped, validated synthetic event mappings.
        run_id: Scheduler run identifier; sanitized before it becomes a path part.
        output_root: Optional root for raw files. Defaults to environment-based
            `COGNISTREAM_RAW_DATA_DIR` or the repository's `data/raw` directory.
        extracted_at: Optional UTC timestamp used by deterministic tests.

    Returns:
        Path to `<output_root>/<safe_run_id>/<source>.json`.

    Raises:
        RawIngestionError: If the source, events, timestamp, or JSON content is
            invalid.
    """
    _source_adapter(source)
    event_list = _validate_event_list(events)
    safe_run_id = sanitize_run_id(run_id)
    extraction_time = _normalize_utc_timestamp(extracted_at)
    root = _resolve_output_root(output_root)
    output_path = root / safe_run_id / f"{source}.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    envelope = {
        "format_version": "1.0",
        "source": source,
        "synthetic": True,
        "run_id": safe_run_id,
        "extracted_at": extraction_time,
        "event_count": len(event_list),
        "events": event_list,
    }
    try:
        serialized = json.dumps(envelope, indent=2, sort_keys=True, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise RawIngestionError("Raw event batch must be JSON serializable.") from exc

    temporary_path = output_path.with_suffix(".json.tmp")
    temporary_path.write_text(serialized + "\n", encoding="utf-8")
    temporary_path.replace(output_path)
    LOGGER.info(
        "Wrote %s synthetic %s events to %s", len(event_list), source, output_path
    )
    return output_path


def summarize_raw_outputs(raw_paths: Iterable[str], run_id: str) -> Dict[str, Any]:
    """Return a small JSON-serializable completion record for an Airflow task log."""
    output_paths = list(raw_paths)
    if not output_paths:
        raise RawIngestionError("At least one raw output path is required.")
    if not all(isinstance(path, str) and path for path in output_paths):
        raise RawIngestionError("Raw output paths must be non-empty strings.")
    summary = {
        "run_id": sanitize_run_id(run_id),
        "source_count": len(output_paths),
        "raw_paths": sorted(output_paths),
    }
    LOGGER.info("Completed raw ingestion run %s", summary["run_id"])
    return summary


def sanitize_run_id(run_id: str) -> str:
    """Create a safe, deterministic directory name from a scheduler run ID."""
    if not isinstance(run_id, str) or not run_id.strip():
        raise RawIngestionError("run_id must be a non-empty string.")
    safe_run_id = re.sub(r"[^A-Za-z0-9_-]+", "_", run_id).strip("_")
    if not safe_run_id:
        raise RawIngestionError("run_id must contain at least one safe character.")
    return safe_run_id[:128]


def _source_adapter(source: str) -> Tuple[Type[Any], Type[Any]]:
    try:
        return _SOURCE_ADAPTERS[source]
    except (KeyError, TypeError) as exc:
        supported = ", ".join(SUPPORTED_SOURCES)
        raise RawIngestionError(f"Unsupported source '{source}'. Expected: {supported}.") from exc


def _validate_event_list(events: Iterable[Mapping[str, Any]]) -> List[Dict[str, Any]]:
    if isinstance(events, (str, bytes)):
        raise RawIngestionError("events must be an iterable of event objects.")
    try:
        event_list = [dict(event) for event in events]
    except (TypeError, ValueError) as exc:
        raise RawIngestionError("events must contain mapping objects.") from exc
    if not event_list:
        raise RawIngestionError("At least one raw event is required.")
    return event_list


def _normalize_utc_timestamp(extracted_at: Optional[datetime]) -> str:
    timestamp = extracted_at or datetime.now(timezone.utc)
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise RawIngestionError("extracted_at must include a timezone.")
    return timestamp.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _resolve_output_root(output_root: Optional[Path]) -> Path:
    if output_root is not None:
        return Path(output_root)
    configured_root = os.getenv("COGNISTREAM_RAW_DATA_DIR")
    return Path(configured_root) if configured_root else DEFAULT_RAW_OUTPUT_ROOT
