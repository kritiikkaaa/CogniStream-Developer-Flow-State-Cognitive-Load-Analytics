"""Deterministic, privacy-safe mock VSCode Activity Watch source."""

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


DEFAULT_ACTIVITYWATCH_SEED = DEFAULT_SYNTHETIC_SEED
ACTIVITYWATCH_SOURCE = "vscode_activitywatch"
_BASE_EVENT_TIME = datetime(2026, 12, 17, 4, 0, tzinfo=timezone.utc)
_CODING_SESSION_DURATIONS = (5_400, 6_300)
_IDLE_DURATIONS = (300, 600)
_SWITCH_TARGET_CATEGORIES = ("browser", "communication")


class MockActivityWatchAPI:
    """Return reproducible Activity Watch-like metadata without network calls."""

    def __init__(self, seed: Optional[int] = None) -> None:
        self._seed = resolve_synthetic_seed(seed)

    @property
    def seed(self) -> int:
        """Return the configured deterministic scenario seed."""
        return self._seed

    def fetch_events(
        self, developer_id: str, team_id: str, project_id: str
    ) -> List[Dict[str, Any]]:
        """Create coding, idle, and app-switch records for one safe scenario.

        Activity is represented only through durations and application categories.
        No file path, window title, source code, keypress, or actual desktop data
        is present in these synthetic records.
        """
        validate_anonymized_identifier(developer_id, "developer_id", "dev_")
        validate_anonymized_identifier(team_id, "team_id", "team_")
        validate_anonymized_identifier(project_id, "project_id", "proj_")

        scenario = random.Random(self._seed)
        event_nonce = scenario.randint(10_000, 99_999)
        coding_duration = scenario.choice(_CODING_SESSION_DURATIONS)
        idle_duration = scenario.choice(_IDLE_DURATIONS)
        switch_target = scenario.choice(_SWITCH_TARGET_CATEGORIES)

        common_context = {
            "developer": {"id": developer_id, "anonymized": True},
            "team": {"id": team_id, "anonymized": True},
            "project": {"id": project_id, "anonymized": True},
            "synthetic": True,
        }
        events = [
            {
                "id": _event_id(self._seed, event_nonce, 1),
                "type": "CodingSessionEvent",
                "created_at": _utc_timestamp(0),
                "duration_seconds": coding_duration,
                **deepcopy(common_context),
                "payload": {
                    "activity_category": "coding",
                    "application_category": "ide",
                    "editor": "vscode",
                },
            },
            {
                "id": _event_id(self._seed, event_nonce, 2),
                "type": "IdleEvent",
                "created_at": _utc_timestamp(coding_duration // 60),
                "duration_seconds": idle_duration,
                **deepcopy(common_context),
                "payload": {
                    "activity_category": "idle",
                    "idle_signal": "activitywatch_idle",
                },
            },
            {
                "id": _event_id(self._seed, event_nonce, 3),
                "type": "ApplicationSwitchEvent",
                "created_at": _utc_timestamp(
                    coding_duration // 60 + idle_duration // 60
                ),
                "duration_seconds": 0,
                **deepcopy(common_context),
                "payload": {
                    "from_application_category": "ide",
                    "to_application_category": switch_target,
                    "switch_reason": "context_change",
                },
            },
        ]
        return deepcopy(events)


def _event_id(seed: int, event_nonce: int, sequence: int) -> str:
    return f"mock-activitywatch-{seed}-{event_nonce}-{sequence:03d}"


def _utc_timestamp(minutes_after_start: int) -> str:
    timestamp = _BASE_EVENT_TIME + timedelta(minutes=minutes_after_start)
    return timestamp.isoformat().replace("+00:00", "Z")
