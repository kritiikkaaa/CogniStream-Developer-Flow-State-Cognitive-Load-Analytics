"""In-memory extractor for synthetic Slack activity metadata.

The adapter validates a minimal, privacy-safe source boundary. It does not write
raw files, schedule work, or normalize records into the unified event contract.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any, Dict, List, Mapping, Protocol, Sequence


SLACK_SOURCE = "slack"
SUPPORTED_SLACK_EVENT_TYPES = frozenset(
    {"NotificationEvent", "MessageEvent", "MentionEvent", "CICDAlertEvent"}
)
REQUIRED_RAW_EVENT_FIELDS = frozenset(
    {
        "id",
        "type",
        "created_at",
        "recipient",
        "workspace",
        "channel",
        "project",
        "payload",
        "synthetic",
    }
)
PROHIBITED_RAW_FIELD_NAMES = frozenset(
    {
        "body",
        "content",
        "diff",
        "email",
        "keystrokes",
        "message",
        "source_code",
        "text",
        "thread",
        "token",
    }
)


class SlackEventClient(Protocol):
    """The small interface required by the Slack extraction adapter."""

    def fetch_events(
        self, developer_id: str, team_id: str, project_id: str
    ) -> List[Dict[str, Any]]:
        """Return source-shaped Slack event dictionaries."""


class SlackExtractionError(RuntimeError):
    """Raised when a Slack client response is unavailable or unsafe."""


class SlackExtractor:
    """Extract privacy-safe synthetic Slack metadata from an injected client."""

    def __init__(self, client: SlackEventClient) -> None:
        self._client = client

    def extract(
        self, developer_id: str, team_id: str, project_id: str
    ) -> List[Dict[str, Any]]:
        """Fetch and validate raw Slack events without persisting or normalizing."""
        _validate_request_identifier(developer_id, "developer_id", "dev_")
        _validate_request_identifier(team_id, "team_id", "team_")
        _validate_request_identifier(project_id, "project_id", "proj_")

        try:
            events = self._client.fetch_events(developer_id, team_id, project_id)
        except Exception as exc:
            raise SlackExtractionError("Unable to fetch synthetic Slack events.") from exc

        if not isinstance(events, list):
            raise SlackExtractionError("Slack client must return a list of events.")

        for index, event in enumerate(events):
            _validate_raw_event(event, index)
        return deepcopy(events)


def _validate_request_identifier(
    value: Any, field_name: str, expected_prefix: str
) -> None:
    if not isinstance(value, str) or not value.strip():
        raise SlackExtractionError(
            f"{field_name} must be a non-empty anonymized identifier."
        )
    if not value.startswith(expected_prefix):
        raise SlackExtractionError(
            f"{field_name} must start with '{expected_prefix}' to remain anonymized."
        )


def _validate_raw_event(event: Any, index: int) -> None:
    if not isinstance(event, Mapping):
        raise SlackExtractionError(f"Slack event {index} must be an object.")

    missing_fields = REQUIRED_RAW_EVENT_FIELDS - set(event)
    if missing_fields:
        raise SlackExtractionError(
            f"Slack event {index} is missing: {', '.join(sorted(missing_fields))}."
        )

    event_type = event["type"]
    if event_type not in SUPPORTED_SLACK_EVENT_TYPES:
        raise SlackExtractionError(
            f"Slack event {index} has unsupported type '{event_type}'."
        )
    if event["synthetic"] is not True:
        raise SlackExtractionError(f"Slack event {index} must be marked synthetic.")

    _validate_nonempty_string(event["id"], "id", index)
    _validate_iso_timestamp(event["created_at"], index)
    _validate_anonymized_nested_id(event["recipient"], "recipient", "id", "dev_", index)
    _validate_anonymized_nested_id(event["workspace"], "workspace", "id", "team_", index)
    _validate_anonymized_nested_id(event["project"], "project", "id", "proj_", index)
    _validate_channel(event["channel"], index)
    if not isinstance(event["payload"], Mapping):
        raise SlackExtractionError(f"Slack event {index} payload must be an object.")
    if _contains_prohibited_field(event):
        raise SlackExtractionError(
            f"Slack event {index} contains a prohibited sensitive field."
        )
    if event_type == "CICDAlertEvent":
        _validate_ci_cd_alert(event["payload"], index)


def _validate_nonempty_string(value: Any, field_name: str, index: int) -> None:
    if not isinstance(value, str) or not value.strip():
        raise SlackExtractionError(
            f"Slack event {index} field '{field_name}' must be a non-empty string."
        )


def _validate_iso_timestamp(value: Any, index: int) -> None:
    _validate_nonempty_string(value, "created_at", index)
    timestamp_value = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed_timestamp = datetime.fromisoformat(timestamp_value)
    except ValueError as exc:
        raise SlackExtractionError(
            f"Slack event {index} created_at must be ISO 8601."
        ) from exc
    if parsed_timestamp.tzinfo is None or parsed_timestamp.utcoffset() is None:
        raise SlackExtractionError(
            f"Slack event {index} created_at must include a timezone."
        )


def _validate_anonymized_nested_id(
    container: Any,
    container_name: str,
    field_name: str,
    expected_prefix: str,
    index: int,
) -> None:
    if not isinstance(container, Mapping):
        raise SlackExtractionError(
            f"Slack event {index} {container_name} must be an object."
        )
    value = container.get(field_name)
    if not isinstance(value, str) or not value.startswith(expected_prefix):
        raise SlackExtractionError(
            f"Slack event {index} {container_name}.{field_name} must start with "
            f"'{expected_prefix}'."
        )


def _validate_channel(container: Any, index: int) -> None:
    if not isinstance(container, Mapping):
        raise SlackExtractionError(f"Slack event {index} channel must be an object.")
    channel_id = container.get("id")
    if not isinstance(channel_id, str) or not channel_id.startswith("channel_"):
        raise SlackExtractionError(
            f"Slack event {index} channel.id must start with 'channel_'."
        )


def _validate_ci_cd_alert(payload: Mapping[str, Any], index: int) -> None:
    if payload.get("alert_source") != "automated_ci_cd":
        raise SlackExtractionError(
            f"Slack event {index} CI/CD alert must identify an automated source."
        )
    if payload.get("status") not in {"passed", "failed", "cancelled"}:
        raise SlackExtractionError(
            f"Slack event {index} CI/CD alert must include a valid status."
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
