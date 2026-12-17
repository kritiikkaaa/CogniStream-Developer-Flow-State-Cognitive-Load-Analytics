"""In-memory extractor for synthetic VSCode Activity Watch activity."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import math
from typing import Any, Dict, List, Mapping, Protocol, Sequence


ACTIVITYWATCH_SOURCE = "vscode_activitywatch"
SUPPORTED_ACTIVITYWATCH_EVENT_TYPES = frozenset(
    {"CodingSessionEvent", "IdleEvent", "ApplicationSwitchEvent"}
)
REQUIRED_RAW_EVENT_FIELDS = frozenset(
    {
        "id",
        "type",
        "created_at",
        "duration_seconds",
        "developer",
        "team",
        "project",
        "payload",
        "synthetic",
    }
)
PROHIBITED_RAW_FIELD_NAMES = frozenset(
    {
        "body",
        "content",
        "email",
        "file_path",
        "keystrokes",
        "source_code",
        "text",
        "token",
        "window_title",
    }
)


class ActivityWatchEventClient(Protocol):
    """The small interface required by the Activity Watch extraction adapter."""

    def fetch_events(
        self, developer_id: str, team_id: str, project_id: str
    ) -> List[Dict[str, Any]]:
        """Return source-shaped Activity Watch event dictionaries."""


class ActivityWatchExtractionError(RuntimeError):
    """Raised when an Activity Watch client response is unavailable or unsafe."""


class ActivityWatchExtractor:
    """Extract privacy-safe synthetic Activity Watch events from an injected client."""

    def __init__(self, client: ActivityWatchEventClient) -> None:
        self._client = client

    def extract(
        self, developer_id: str, team_id: str, project_id: str
    ) -> List[Dict[str, Any]]:
        """Fetch and validate raw events without persisting or normalizing them."""
        _validate_request_identifier(developer_id, "developer_id", "dev_")
        _validate_request_identifier(team_id, "team_id", "team_")
        _validate_request_identifier(project_id, "project_id", "proj_")

        try:
            events = self._client.fetch_events(developer_id, team_id, project_id)
        except Exception as exc:
            raise ActivityWatchExtractionError(
                "Unable to fetch synthetic Activity Watch events."
            ) from exc

        if not isinstance(events, list):
            raise ActivityWatchExtractionError(
                "Activity Watch client must return a list of events."
            )

        for index, event in enumerate(events):
            _validate_raw_event(event, index)
        return deepcopy(events)


def _validate_request_identifier(
    value: Any, field_name: str, expected_prefix: str
) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ActivityWatchExtractionError(
            f"{field_name} must be a non-empty anonymized identifier."
        )
    if not value.startswith(expected_prefix):
        raise ActivityWatchExtractionError(
            f"{field_name} must start with '{expected_prefix}' to remain anonymized."
        )


def _validate_raw_event(event: Any, index: int) -> None:
    if not isinstance(event, Mapping):
        raise ActivityWatchExtractionError(
            f"Activity Watch event {index} must be an object."
        )

    missing_fields = REQUIRED_RAW_EVENT_FIELDS - set(event)
    if missing_fields:
        raise ActivityWatchExtractionError(
            "Activity Watch event "
            f"{index} is missing: {', '.join(sorted(missing_fields))}."
        )

    event_type = event["type"]
    if event_type not in SUPPORTED_ACTIVITYWATCH_EVENT_TYPES:
        raise ActivityWatchExtractionError(
            f"Activity Watch event {index} has unsupported type '{event_type}'."
        )
    if event["synthetic"] is not True:
        raise ActivityWatchExtractionError(
            f"Activity Watch event {index} must be marked synthetic."
        )

    _validate_nonempty_string(event["id"], "id", index)
    _validate_iso_timestamp(event["created_at"], index)
    _validate_duration(event["duration_seconds"], index)
    _validate_anonymized_nested_id(event["developer"], "developer", "id", "dev_", index)
    _validate_anonymized_nested_id(event["team"], "team", "id", "team_", index)
    _validate_anonymized_nested_id(event["project"], "project", "id", "proj_", index)
    if not isinstance(event["payload"], Mapping):
        raise ActivityWatchExtractionError(
            f"Activity Watch event {index} payload must be an object."
        )
    if _contains_prohibited_field(event):
        raise ActivityWatchExtractionError(
            f"Activity Watch event {index} contains a prohibited sensitive field."
        )
    _validate_event_payload(event_type, event["payload"], index)


def _validate_nonempty_string(value: Any, field_name: str, index: int) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ActivityWatchExtractionError(
            f"Activity Watch event {index} field '{field_name}' must be a non-empty string."
        )


def _validate_iso_timestamp(value: Any, index: int) -> None:
    _validate_nonempty_string(value, "created_at", index)
    timestamp_value = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed_timestamp = datetime.fromisoformat(timestamp_value)
    except ValueError as exc:
        raise ActivityWatchExtractionError(
            f"Activity Watch event {index} created_at must be ISO 8601."
        ) from exc
    if parsed_timestamp.tzinfo is None or parsed_timestamp.utcoffset() is None:
        raise ActivityWatchExtractionError(
            f"Activity Watch event {index} created_at must include a timezone."
        )


def _validate_duration(value: Any, index: int) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ActivityWatchExtractionError(
            f"Activity Watch event {index} duration_seconds must be a non-negative number."
        )
    if not math.isfinite(value) or value < 0:
        raise ActivityWatchExtractionError(
            f"Activity Watch event {index} duration_seconds must be finite and non-negative."
        )


def _validate_anonymized_nested_id(
    container: Any,
    container_name: str,
    field_name: str,
    expected_prefix: str,
    index: int,
) -> None:
    if not isinstance(container, Mapping):
        raise ActivityWatchExtractionError(
            f"Activity Watch event {index} {container_name} must be an object."
        )
    value = container.get(field_name)
    if not isinstance(value, str) or not value.startswith(expected_prefix):
        raise ActivityWatchExtractionError(
            f"Activity Watch event {index} {container_name}.{field_name} must start with "
            f"'{expected_prefix}'."
        )


def _validate_event_payload(
    event_type: str, payload: Mapping[str, Any], index: int
) -> None:
    if event_type == "CodingSessionEvent":
        if payload.get("activity_category") != "coding":
            raise ActivityWatchExtractionError(
                f"Activity Watch event {index} coding session must be categorized as coding."
            )
    elif event_type == "IdleEvent":
        if payload.get("activity_category") != "idle":
            raise ActivityWatchExtractionError(
                f"Activity Watch event {index} idle event must be categorized as idle."
            )
    elif event_type == "ApplicationSwitchEvent":
        if not payload.get("from_application_category") or not payload.get(
            "to_application_category"
        ):
            raise ActivityWatchExtractionError(
                f"Activity Watch event {index} app switch must name safe categories."
            )


def _contains_prohibited_field(value: Any) -> bool:
    if isinstance(value, Mapping):
        for key, nested_value in value.items():
            if isinstance(key, str) and key.lower() in PROHIBITED_RAW_FIELD_NAMES:
                return True
            if _contains_prohibited_field(nested_value):
                return True
    elif isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return any(_contains_prohibited_field(item) for item in value)
    return False
