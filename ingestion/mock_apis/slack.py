"""Deterministic, privacy-safe mock Slack activity source.

The source emits anonymized metadata for notifications, messages, mentions, and
automated CI/CD alerts. It never calls Slack or includes message text, private
channel names, credentials, or real workspace identities.
"""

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


DEFAULT_SLACK_SEED = DEFAULT_SYNTHETIC_SEED
SLACK_SOURCE = "slack"
_BASE_EVENT_TIME = datetime(2026, 12, 16, 4, 0, tzinfo=timezone.utc)
_NOTIFICATION_CLASSES = ("thread_update", "reaction_update", "channel_update")
_MESSAGE_KINDS = ("team_update", "workflow_update", "coordination_note")
_ALERT_SEVERITIES = ("medium", "high")


class MockSlackAPI:
    """Return reproducible Slack-like metadata without making network calls."""

    def __init__(self, seed: Optional[int] = None) -> None:
        self._seed = resolve_synthetic_seed(seed)

    @property
    def seed(self) -> int:
        """Return the configured deterministic scenario seed."""
        return self._seed

    def fetch_events(
        self, developer_id: str, team_id: str, project_id: str
    ) -> List[Dict[str, Any]]:
        """Create raw synthetic Slack events for one anonymized developer context.

        Each record contains safe event metadata only. A `MessageEvent` represents
        delivery metadata, never message text, while `CICDAlertEvent` represents an
        automated failed-build alert that can later be analyzed as an interruption.
        """
        validate_anonymized_identifier(developer_id, "developer_id", "dev_")
        validate_anonymized_identifier(team_id, "team_id", "team_")
        validate_anonymized_identifier(project_id, "project_id", "proj_")

        scenario = random.Random(self._seed)
        event_nonce = scenario.randint(10_000, 99_999)
        message_reference = scenario.randint(1_000, 9_999)
        pipeline_number = scenario.randint(100, 999)
        notification_class = scenario.choice(_NOTIFICATION_CLASSES)
        message_kind = scenario.choice(_MESSAGE_KINDS)
        alert_severity = scenario.choice(_ALERT_SEVERITIES)

        common_context = {
            "recipient": {"id": developer_id, "anonymized": True},
            "workspace": {"id": team_id, "anonymized": True},
            "channel": {
                "id": f"channel_{team_id}_engineering",
                "classification": "team",
            },
            "project": {"id": project_id, "anonymized": True},
            "synthetic": True,
        }
        events = [
            {
                "id": _event_id(self._seed, event_nonce, 1),
                "type": "NotificationEvent",
                "created_at": _utc_timestamp(0),
                **deepcopy(common_context),
                "payload": {
                    "notification_class": notification_class,
                    "priority": "normal",
                    "message_reference": f"synthetic-slack-{message_reference}",
                },
            },
            {
                "id": _event_id(self._seed, event_nonce, 2),
                "type": "MessageEvent",
                "created_at": _utc_timestamp(12),
                **deepcopy(common_context),
                "payload": {
                    "message_kind": message_kind,
                    "delivery": "metadata_only",
                    "message_reference": f"synthetic-slack-{message_reference + 1}",
                },
            },
            {
                "id": _event_id(self._seed, event_nonce, 3),
                "type": "MentionEvent",
                "created_at": _utc_timestamp(20),
                **deepcopy(common_context),
                "payload": {
                    "mention_scope": "channel",
                    "recipient_role": "developer",
                    "message_reference": f"synthetic-slack-{message_reference + 2}",
                },
            },
            {
                "id": _event_id(self._seed, event_nonce, 4),
                "type": "CICDAlertEvent",
                "created_at": _utc_timestamp(30),
                **deepcopy(common_context),
                "payload": {
                    "alert_source": "automated_ci_cd",
                    "pipeline_id": f"synthetic-pipeline-{pipeline_number}",
                    "status": "failed",
                    "alert_severity": alert_severity,
                },
            },
        ]
        return deepcopy(events)


def _event_id(seed: int, event_nonce: int, sequence: int) -> str:
    return f"mock-slack-{seed}-{event_nonce}-{sequence:03d}"


def _utc_timestamp(minutes_after_start: int) -> str:
    timestamp = _BASE_EVENT_TIME + timedelta(minutes=minutes_after_start)
    return timestamp.isoformat().replace("+00:00", "Z")
