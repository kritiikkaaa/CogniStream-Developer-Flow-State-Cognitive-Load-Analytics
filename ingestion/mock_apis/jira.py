"""Deterministic, privacy-safe mock Jira ticket activity source."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import random
from typing import Any, Dict, List, Optional

from ingestion.mock_apis._shared import (
    DEFAULT_SYNTHETIC_SEED,
    resolve_synthetic_seed,
    validate_anonymized_identifier,
)


DEFAULT_JIRA_SEED = DEFAULT_SYNTHETIC_SEED
JIRA_SOURCE = "jira"
_BASE_EVENT_TIME = datetime(2026, 12, 17, 7, 0, tzinfo=timezone.utc)
_ISSUE_TYPES = ("story", "task")


class MockJiraAPI:
    """Return reproducible Jira-like ticket-state metadata without network calls."""

    def __init__(self, seed: Optional[int] = None) -> None:
        self._seed = resolve_synthetic_seed(seed)

    @property
    def seed(self) -> int:
        """Return the configured deterministic scenario seed."""
        return self._seed

    def fetch_events(
        self, developer_id: str, team_id: str, project_id: str
    ) -> List[Dict[str, Any]]:
        """Create start, transition, and completion records for one mock ticket.

        Records include anonymized ticket and state metadata only. They deliberately
        exclude issue summary, description, comments, attachments, and real users.
        """
        validate_anonymized_identifier(developer_id, "developer_id", "dev_")
        validate_anonymized_identifier(team_id, "team_id", "team_")
        validate_anonymized_identifier(project_id, "project_id", "proj_")

        scenario = random.Random(self._seed)
        event_nonce = scenario.randint(10_000, 99_999)
        ticket_number = scenario.randint(100, 999)
        issue_type = scenario.choice(_ISSUE_TYPES)
        common_context = {
            "actor": {"id": developer_id, "anonymized": True},
            "team": {"id": team_id, "anonymized": True},
            "project": {"id": project_id, "anonymized": True},
            "ticket": {
                "id": f"ticket_{ticket_number}",
                "issue_type": issue_type,
                "anonymized": True,
            },
            "synthetic": True,
        }
        events = [
            {
                "id": _event_id(self._seed, event_nonce, 1),
                "type": "TicketStartedEvent",
                "created_at": _utc_timestamp(0),
                **deepcopy(common_context),
                "payload": {
                    "transition_type": "start",
                    "from_status": "todo",
                    "to_status": "in_progress",
                },
            },
            {
                "id": _event_id(self._seed, event_nonce, 2),
                "type": "TicketTransitionEvent",
                "created_at": _utc_timestamp(45),
                **deepcopy(common_context),
                "payload": {
                    "transition_type": "status_change",
                    "from_status": "in_progress",
                    "to_status": "in_review",
                },
            },
            {
                "id": _event_id(self._seed, event_nonce, 3),
                "type": "TicketCompletedEvent",
                "created_at": _utc_timestamp(90),
                **deepcopy(common_context),
                "payload": {
                    "transition_type": "complete",
                    "from_status": "in_review",
                    "to_status": "done",
                },
            },
        ]
        return deepcopy(events)


def _event_id(seed: int, event_nonce: int, sequence: int) -> str:
    return f"mock-jira-{seed}-{event_nonce}-{sequence:03d}"


def _utc_timestamp(minutes_after_start: int) -> str:
    timestamp = _BASE_EVENT_TIME + timedelta(minutes=minutes_after_start)
    return timestamp.isoformat().replace("+00:00", "Z")
