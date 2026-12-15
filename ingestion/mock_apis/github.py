"""Deterministic, privacy-safe mock GitHub activity source.

The implementation intentionally simulates only synthetic, anonymized activity.
It does not call GitHub, read repository contents, retain commit messages, or
collect real user identities. The returned records are source-shaped raw events;
normalization and raw-file persistence are scheduled for later development days.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import os
import random
from typing import Any, Dict, List, Optional


DEFAULT_GITHUB_SEED = 20261214
GITHUB_SOURCE = "github"
_BASE_EVENT_TIME = datetime(2026, 12, 15, 4, 0, tzinfo=timezone.utc)
_REPOSITORY_ACTIVITY_ACTIONS = (
    "branch_protection_updated",
    "release_published",
    "repository_settings_updated",
)


class MockGitHubAPI:
    """Return reproducible GitHub-like activity without making network calls.

    A caller may pass a seed directly or configure `COGNISTREAM_SYNTHETIC_SEED` in
    its environment. Direct seed input takes precedence. The source emits a small
    representative scenario: a commit push, a pull-request action, and a safe
    repository-activity event.
    """

    def __init__(self, seed: Optional[int] = None) -> None:
        self._seed = resolve_synthetic_seed(seed)

    @property
    def seed(self) -> int:
        """Return the configured deterministic scenario seed."""
        return self._seed

    def fetch_events(
        self, developer_id: str, team_id: str, project_id: str
    ) -> List[Dict[str, Any]]:
        """Create synthetic source-shaped GitHub events for one developer context.

        Args:
            developer_id: Anonymized identifier beginning with ``dev_``.
            team_id: Anonymized identifier beginning with ``team_``.
            project_id: Anonymized identifier beginning with ``proj_``.

        Returns:
            A fresh list of three raw, synthetic event dictionaries. Each event
            carries a UTC `created_at` value and contains no source code, commit
            message, private text, credential, or real account information.

        Raises:
            ValueError: If an identifier or seed configuration is invalid.
        """
        _validate_anonymized_identifier(developer_id, "developer_id", "dev_")
        _validate_anonymized_identifier(team_id, "team_id", "team_")
        _validate_anonymized_identifier(project_id, "project_id", "proj_")

        scenario = random.Random(self._seed)
        event_nonce = scenario.randint(10_000, 99_999)
        commit_count = scenario.randint(1, 3)
        pull_request_number = scenario.randint(100, 999)
        activity_action = scenario.choice(_REPOSITORY_ACTIVITY_ACTIONS)

        events = [
            self._build_push_event(
                developer_id,
                team_id,
                project_id,
                event_nonce,
                commit_count,
            ),
            self._build_pull_request_event(
                developer_id,
                team_id,
                project_id,
                event_nonce,
                pull_request_number,
            ),
            self._build_repository_activity_event(
                developer_id,
                team_id,
                project_id,
                event_nonce,
                activity_action,
            ),
        ]
        return deepcopy(events)

    def _build_push_event(
        self,
        developer_id: str,
        team_id: str,
        project_id: str,
        event_nonce: int,
        commit_count: int,
    ) -> Dict[str, Any]:
        return {
            "id": _event_id(self._seed, event_nonce, 1),
            "type": "PushEvent",
            "created_at": _utc_timestamp(0),
            "actor": {"login": developer_id, "anonymized": True},
            "organization": {"id": team_id, "anonymized": True},
            "repository": {"id": project_id, "name": project_id},
            "payload": {
                "ref": "refs/heads/main",
                "size": commit_count,
                "distinct_size": commit_count,
                "commit_ids": [
                    f"synthetic-commit-{self._seed}-{index}"
                    for index in range(1, commit_count + 1)
                ],
            },
            "synthetic": True,
        }

    def _build_pull_request_event(
        self,
        developer_id: str,
        team_id: str,
        project_id: str,
        event_nonce: int,
        pull_request_number: int,
    ) -> Dict[str, Any]:
        return {
            "id": _event_id(self._seed, event_nonce, 2),
            "type": "PullRequestEvent",
            "created_at": _utc_timestamp(20),
            "actor": {"login": developer_id, "anonymized": True},
            "organization": {"id": team_id, "anonymized": True},
            "repository": {"id": project_id, "name": project_id},
            "payload": {
                "action": "opened",
                "pull_request_number": pull_request_number,
                "draft": False,
            },
            "synthetic": True,
        }

    def _build_repository_activity_event(
        self,
        developer_id: str,
        team_id: str,
        project_id: str,
        event_nonce: int,
        activity_action: str,
    ) -> Dict[str, Any]:
        return {
            "id": _event_id(self._seed, event_nonce, 3),
            "type": "RepositoryActivityEvent",
            "created_at": _utc_timestamp(35),
            "actor": {"login": developer_id, "anonymized": True},
            "organization": {"id": team_id, "anonymized": True},
            "repository": {"id": project_id, "name": project_id},
            "payload": {"action": activity_action},
            "synthetic": True,
        }


def resolve_synthetic_seed(seed: Optional[int] = None) -> int:
    """Resolve a non-negative seed from an argument or environment variable."""
    candidate: Any = seed
    if candidate is None:
        candidate = os.getenv("COGNISTREAM_SYNTHETIC_SEED", DEFAULT_GITHUB_SEED)

    if isinstance(candidate, (bool, float)):
        raise ValueError("Synthetic seed must be a non-negative integer.")
    try:
        resolved_seed = int(candidate)
    except (TypeError, ValueError) as exc:
        raise ValueError("Synthetic seed must be a non-negative integer.") from exc

    if resolved_seed < 0:
        raise ValueError("Synthetic seed must be a non-negative integer.")
    return resolved_seed


def _event_id(seed: int, event_nonce: int, sequence: int) -> str:
    return f"mock-github-{seed}-{event_nonce}-{sequence:03d}"


def _utc_timestamp(minutes_after_start: int) -> str:
    timestamp = _BASE_EVENT_TIME + timedelta(minutes=minutes_after_start)
    return timestamp.isoformat().replace("+00:00", "Z")


def _validate_anonymized_identifier(
    value: Any, field_name: str, expected_prefix: str
) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty anonymized identifier.")
    if not value.startswith(expected_prefix):
        raise ValueError(
            f"{field_name} must start with '{expected_prefix}' to remain anonymized."
        )
