"""Validation for CogniStream's proposed normalized event contract.

This module intentionally contains no source extraction or transformation pipeline.
It establishes the small, privacy-aware boundary that future source adapters must
meet before a record can enter the normalized processing layer.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import json
import math
from typing import Any, Dict, Mapping


ALLOWED_SOURCES = frozenset({"github", "slack", "vscode_activitywatch", "jira"})
REQUIRED_FIELDS = frozenset(
    {
        "event_id",
        "developer_id",
        "team_id",
        "source",
        "event_type",
        "event_timestamp",
        "metadata",
    }
)
OPTIONAL_FIELDS = frozenset(
    {"duration_seconds", "project_id", "interruption_category"}
)
CONTRACT_FIELDS = REQUIRED_FIELDS | OPTIONAL_FIELDS


class EventValidationError(ValueError):
    """Raised when a record does not satisfy the normalized event contract."""


def validate_event(event: Mapping[str, Any]) -> Dict[str, Any]:
    """Validate and normalize a proposed unified event record.

    Args:
        event: A JSON-like mapping using the documented unified-event fields.

    Returns:
        A deep-copied normalized dictionary. Its timestamp is canonical ISO 8601
        UTC (`Z`) format, and absent optional fields are omitted.

    Raises:
        EventValidationError: If a required field is missing, an unsupported source
            is used, a timestamp lacks timezone information, or a field violates
            the contract.

    Raw provider payloads are deliberately not accepted here. Future extractors
    must persist them independently and map only privacy-safe attributes into this
    record and its `metadata` object.
    """
    if not isinstance(event, Mapping):
        raise EventValidationError("Event must be a mapping.")

    provided_fields = set(event)
    missing_fields = REQUIRED_FIELDS - provided_fields
    if missing_fields:
        raise EventValidationError(
            "Missing required field(s): " + ", ".join(sorted(missing_fields))
        )

    unexpected_fields = provided_fields - CONTRACT_FIELDS
    if unexpected_fields:
        raise EventValidationError(
            "Unexpected top-level field(s): " + ", ".join(sorted(unexpected_fields))
        )

    normalized: Dict[str, Any] = deepcopy(dict(event))
    for field_name in ("event_id", "developer_id", "team_id", "event_type"):
        _require_nonempty_string(normalized[field_name], field_name)

    source = normalized["source"]
    _require_nonempty_string(source, "source")
    if source not in ALLOWED_SOURCES:
        raise EventValidationError(
            "source must be one of: " + ", ".join(sorted(ALLOWED_SOURCES))
        )

    normalized["event_timestamp"] = _normalize_timestamp(
        normalized["event_timestamp"]
    )

    metadata = normalized["metadata"]
    if not isinstance(metadata, Mapping):
        raise EventValidationError("metadata must be a JSON object.")
    try:
        json.dumps(metadata, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise EventValidationError("metadata must be JSON serializable.") from exc
    normalized["metadata"] = deepcopy(dict(metadata))

    _validate_optional_string(normalized, "project_id")
    _validate_optional_string(normalized, "interruption_category")
    _validate_duration(normalized)
    _drop_none_optional_fields(normalized)
    return normalized


def _require_nonempty_string(value: Any, field_name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise EventValidationError(f"{field_name} must be a non-empty string.")


def _normalize_timestamp(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise EventValidationError(
            "event_timestamp must be a non-empty ISO 8601 timestamp string."
        )

    timestamp_value = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed_timestamp = datetime.fromisoformat(timestamp_value)
    except ValueError as exc:
        raise EventValidationError(
            "event_timestamp must use ISO 8601 format."
        ) from exc

    if parsed_timestamp.tzinfo is None or parsed_timestamp.utcoffset() is None:
        raise EventValidationError("event_timestamp must include a timezone offset.")

    utc_timestamp = parsed_timestamp.astimezone(timezone.utc)
    return utc_timestamp.isoformat().replace("+00:00", "Z")


def _validate_optional_string(event: Dict[str, Any], field_name: str) -> None:
    if field_name in event and event[field_name] is not None:
        _require_nonempty_string(event[field_name], field_name)


def _validate_duration(event: Dict[str, Any]) -> None:
    if "duration_seconds" not in event or event["duration_seconds"] is None:
        return

    duration_seconds = event["duration_seconds"]
    if isinstance(duration_seconds, bool) or not isinstance(
        duration_seconds, (int, float)
    ):
        raise EventValidationError("duration_seconds must be a non-negative number.")
    if not math.isfinite(duration_seconds) or duration_seconds < 0:
        raise EventValidationError(
            "duration_seconds must be a finite, non-negative number."
        )


def _drop_none_optional_fields(event: Dict[str, Any]) -> None:
    for field_name in OPTIONAL_FIELDS:
        if event.get(field_name) is None:
            event.pop(field_name, None)
