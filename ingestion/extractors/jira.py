"""In-memory extractor for synthetic Jira ticket activity."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any, Dict, List, Mapping, Protocol, Sequence


JIRA_SOURCE = "jira"
SUPPORTED_JIRA_EVENT_TYPES = frozenset(
    {"TicketStartedEvent", "TicketTransitionEvent", "TicketCompletedEvent"}
)
REQUIRED_RAW_EVENT_FIELDS = frozenset(
    {
        "id",
        "type",
        "created_at",
        "actor",
        "team",
        "project",
        "ticket",
        "payload",
        "synthetic",
    }
)
PROHIBITED_RAW_FIELD_NAMES = frozenset(
    {
        "attachment",
        "body",
        "comment",
        "content",
        "description",
        "email",
        "source_code",
        "summary",
        "text",
        "token",
    }
)


class JiraEventClient(Protocol):
    """The small interface required by the Jira extraction adapter."""

    def fetch_events(
        self, developer_id: str, team_id: str, project_id: str
    ) -> List[Dict[str, Any]]:
        """Return source-shaped Jira event dictionaries."""


class JiraExtractionError(RuntimeError):
    """Raised when a Jira client response is unavailable or unsafe."""


class JiraExtractor:
    """Extract privacy-safe synthetic Jira state metadata from an injected client."""

    def __init__(self, client: JiraEventClient) -> None:
        self._client = client

    def extract(
        self, developer_id: str, team_id: str, project_id: str
    ) -> List[Dict[str, Any]]:
        """Fetch and validate raw Jira events without persisting or normalizing."""
        _validate_request_identifier(developer_id, "developer_id", "dev_")
        _validate_request_identifier(team_id, "team_id", "team_")
        _validate_request_identifier(project_id, "project_id", "proj_")

        try:
            events = self._client.fetch_events(developer_id, team_id, project_id)
        except Exception as exc:
            raise JiraExtractionError("Unable to fetch synthetic Jira events.") from exc

        if not isinstance(events, list):
            raise JiraExtractionError("Jira client must return a list of events.")

        for index, event in enumerate(events):
            _validate_raw_event(event, index)
        return deepcopy(events)


def _validate_request_identifier(
    value: Any, field_name: str, expected_prefix: str
) -> None:
    if not isinstance(value, str) or not value.strip():
        raise JiraExtractionError(
            f"{field_name} must be a non-empty anonymized identifier."
        )
    if not value.startswith(expected_prefix):
        raise JiraExtractionError(
            f"{field_name} must start with '{expected_prefix}' to remain anonymized."
        )


def _validate_raw_event(event: Any, index: int) -> None:
    if not isinstance(event, Mapping):
        raise JiraExtractionError(f"Jira event {index} must be an object.")

    missing_fields = REQUIRED_RAW_EVENT_FIELDS - set(event)
    if missing_fields:
        raise JiraExtractionError(
            f"Jira event {index} is missing: {', '.join(sorted(missing_fields))}."
        )

    event_type = event["type"]
    if event_type not in SUPPORTED_JIRA_EVENT_TYPES:
        raise JiraExtractionError(
            f"Jira event {index} has unsupported type '{event_type}'."
        )
    if event["synthetic"] is not True:
        raise JiraExtractionError(f"Jira event {index} must be marked synthetic.")

    _validate_nonempty_string(event["id"], "id", index)
    _validate_iso_timestamp(event["created_at"], index)
    _validate_anonymized_nested_id(event["actor"], "actor", "id", "dev_", index)
    _validate_anonymized_nested_id(event["team"], "team", "id", "team_", index)
    _validate_anonymized_nested_id(event["project"], "project", "id", "proj_", index)
    _validate_ticket(event["ticket"], index)
    if not isinstance(event["payload"], Mapping):
        raise JiraExtractionError(f"Jira event {index} payload must be an object.")
    if _contains_prohibited_field(event):
        raise JiraExtractionError(
            f"Jira event {index} contains a prohibited sensitive field."
        )
    _validate_transition(event_type, event["payload"], index)


def _validate_nonempty_string(value: Any, field_name: str, index: int) -> None:
    if not isinstance(value, str) or not value.strip():
        raise JiraExtractionError(
            f"Jira event {index} field '{field_name}' must be a non-empty string."
        )


def _validate_iso_timestamp(value: Any, index: int) -> None:
    _validate_nonempty_string(value, "created_at", index)
    timestamp_value = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed_timestamp = datetime.fromisoformat(timestamp_value)
    except ValueError as exc:
        raise JiraExtractionError(
            f"Jira event {index} created_at must be ISO 8601."
        ) from exc
    if parsed_timestamp.tzinfo is None or parsed_timestamp.utcoffset() is None:
        raise JiraExtractionError(
            f"Jira event {index} created_at must include a timezone."
        )


def _validate_anonymized_nested_id(
    container: Any,
    container_name: str,
    field_name: str,
    expected_prefix: str,
    index: int,
) -> None:
    if not isinstance(container, Mapping):
        raise JiraExtractionError(f"Jira event {index} {container_name} must be an object.")
    value = container.get(field_name)
    if not isinstance(value, str) or not value.startswith(expected_prefix):
        raise JiraExtractionError(
            f"Jira event {index} {container_name}.{field_name} must start with "
            f"'{expected_prefix}'."
        )


def _validate_ticket(container: Any, index: int) -> None:
    if not isinstance(container, Mapping):
        raise JiraExtractionError(f"Jira event {index} ticket must be an object.")
    ticket_id = container.get("id")
    if not isinstance(ticket_id, str) or not ticket_id.startswith("ticket_"):
        raise JiraExtractionError(
            f"Jira event {index} ticket.id must start with 'ticket_'."
        )


def _validate_transition(
    event_type: str, payload: Mapping[str, Any], index: int
) -> None:
    if not payload.get("from_status") or not payload.get("to_status"):
        raise JiraExtractionError(
            f"Jira event {index} must include safe status-transition metadata."
        )
    if event_type == "TicketStartedEvent":
        if payload.get("transition_type") != "start" or payload.get("to_status") != "in_progress":
            raise JiraExtractionError(
                f"Jira event {index} start event must enter in_progress."
            )
    elif event_type == "TicketCompletedEvent":
        if payload.get("transition_type") != "complete" or payload.get("to_status") != "done":
            raise JiraExtractionError(
                f"Jira event {index} completion event must enter done."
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
