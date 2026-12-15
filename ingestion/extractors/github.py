"""In-memory extractor for synthetic GitHub activity.

This Day 3 adapter reads a mock client's raw events and validates their minimum
safe shape. It deliberately does not write files, schedule jobs, or convert data
to the unified event contract; those responsibilities belong to later days.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any, Dict, List, Mapping, Protocol, Sequence


GITHUB_SOURCE = "github"
SUPPORTED_GITHUB_EVENT_TYPES = frozenset(
    {"PushEvent", "PullRequestEvent", "RepositoryActivityEvent"}
)
REQUIRED_RAW_EVENT_FIELDS = frozenset(
    {
        "id",
        "type",
        "created_at",
        "actor",
        "organization",
        "repository",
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
        "token",
    }
)


class GitHubEventClient(Protocol):
    """The small interface required by the GitHub extraction adapter."""

    def fetch_events(
        self, developer_id: str, team_id: str, project_id: str
    ) -> List[Dict[str, Any]]:
        """Return source-shaped event dictionaries."""


class GitHubExtractionError(RuntimeError):
    """Raised when a GitHub client response is unavailable or unsafe."""


class GitHubExtractor:
    """Extract privacy-safe synthetic GitHub events from an injected client."""

    def __init__(self, client: GitHubEventClient) -> None:
        self._client = client

    def extract(
        self, developer_id: str, team_id: str, project_id: str
    ) -> List[Dict[str, Any]]:
        """Fetch and validate raw GitHub events without persisting or normalizing.

        The returned deep copy remains a raw source boundary. Day 6 will add raw
        JSON persistence; Day 10 will map records to the normalized event contract.
        """
        _validate_request_identifier(developer_id, "developer_id", "dev_")
        _validate_request_identifier(team_id, "team_id", "team_")
        _validate_request_identifier(project_id, "project_id", "proj_")

        try:
            events = self._client.fetch_events(developer_id, team_id, project_id)
        except Exception as exc:
            raise GitHubExtractionError("Unable to fetch synthetic GitHub events.") from exc

        if not isinstance(events, list):
            raise GitHubExtractionError("GitHub client must return a list of events.")

        for index, event in enumerate(events):
            _validate_raw_event(event, index)
        return deepcopy(events)


def _validate_request_identifier(
    value: Any, field_name: str, expected_prefix: str
) -> None:
    if not isinstance(value, str) or not value.strip():
        raise GitHubExtractionError(
            f"{field_name} must be a non-empty anonymized identifier."
        )
    if not value.startswith(expected_prefix):
        raise GitHubExtractionError(
            f"{field_name} must start with '{expected_prefix}' to remain anonymized."
        )


def _validate_raw_event(event: Any, index: int) -> None:
    if not isinstance(event, Mapping):
        raise GitHubExtractionError(f"GitHub event {index} must be an object.")

    missing_fields = REQUIRED_RAW_EVENT_FIELDS - set(event)
    if missing_fields:
        raise GitHubExtractionError(
            f"GitHub event {index} is missing: {', '.join(sorted(missing_fields))}."
        )

    event_type = event["type"]
    if event_type not in SUPPORTED_GITHUB_EVENT_TYPES:
        raise GitHubExtractionError(
            f"GitHub event {index} has unsupported type '{event_type}'."
        )
    if event["synthetic"] is not True:
        raise GitHubExtractionError(f"GitHub event {index} must be marked synthetic.")

    _validate_nonempty_string(event["id"], "id", index)
    _validate_iso_timestamp(event["created_at"], index)
    _validate_anonymized_nested_id(event["actor"], "actor", "login", "dev_", index)
    _validate_anonymized_nested_id(
        event["organization"], "organization", "id", "team_", index
    )
    _validate_anonymized_nested_id(
        event["repository"], "repository", "id", "proj_", index
    )
    if not isinstance(event["payload"], Mapping):
        raise GitHubExtractionError(f"GitHub event {index} payload must be an object.")
    if _contains_prohibited_field(event):
        raise GitHubExtractionError(
            f"GitHub event {index} contains a prohibited sensitive field."
        )


def _validate_nonempty_string(value: Any, field_name: str, index: int) -> None:
    if not isinstance(value, str) or not value.strip():
        raise GitHubExtractionError(
            f"GitHub event {index} field '{field_name}' must be a non-empty string."
        )


def _validate_iso_timestamp(value: Any, index: int) -> None:
    _validate_nonempty_string(value, "created_at", index)
    timestamp_value = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed_timestamp = datetime.fromisoformat(timestamp_value)
    except ValueError as exc:
        raise GitHubExtractionError(
            f"GitHub event {index} created_at must be ISO 8601."
        ) from exc
    if parsed_timestamp.tzinfo is None or parsed_timestamp.utcoffset() is None:
        raise GitHubExtractionError(
            f"GitHub event {index} created_at must include a timezone."
        )


def _validate_anonymized_nested_id(
    container: Any,
    container_name: str,
    field_name: str,
    expected_prefix: str,
    index: int,
) -> None:
    if not isinstance(container, Mapping):
        raise GitHubExtractionError(
            f"GitHub event {index} {container_name} must be an object."
        )
    value = container.get(field_name)
    if not isinstance(value, str) or not value.startswith(expected_prefix):
        raise GitHubExtractionError(
            f"GitHub event {index} {container_name}.{field_name} must start with "
            f"'{expected_prefix}'."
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
