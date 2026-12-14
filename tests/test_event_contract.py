"""Tests for the Day 2 unified-event contract foundation."""

import unittest

from processing.event_contract import EventValidationError, validate_event


def _valid_event():
    return {
        "event_id": "evt-github-001",
        "developer_id": "dev_001",
        "team_id": "team_alpha",
        "source": "github",
        "event_type": "commit_created",
        "event_timestamp": "2026-12-14T09:30:00+05:30",
        "project_id": "proj_cognistream",
        "metadata": {"repository": "synthetic-repository", "commit_count": 1},
    }


class EventContractTests(unittest.TestCase):
    """Validate contract invariants without extracting any source data."""

    def test_valid_event_is_normalized_to_utc(self):
        event = validate_event(_valid_event())

        self.assertEqual(event["event_timestamp"], "2026-12-14T04:00:00Z")
        self.assertEqual(event["metadata"]["repository"], "synthetic-repository")

    def test_optional_fields_can_be_omitted(self):
        candidate = _valid_event()
        candidate.pop("project_id")
        event = validate_event(candidate)

        self.assertNotIn("project_id", event)
        self.assertNotIn("duration_seconds", event)

    def test_naive_timestamp_is_rejected(self):
        candidate = _valid_event()
        candidate["event_timestamp"] = "2026-12-14T09:30:00"

        with self.assertRaisesRegex(EventValidationError, "timezone"):
            validate_event(candidate)

    def test_unknown_source_is_rejected(self):
        candidate = _valid_event()
        candidate["source"] = "calendar"

        with self.assertRaisesRegex(EventValidationError, "source must be one of"):
            validate_event(candidate)

    def test_uncontracted_top_level_data_is_rejected(self):
        candidate = _valid_event()
        candidate["message_content"] = "Private text must not enter the contract."

        with self.assertRaisesRegex(EventValidationError, "Unexpected top-level"):
            validate_event(candidate)

    def test_negative_duration_is_rejected(self):
        candidate = _valid_event()
        candidate["duration_seconds"] = -1

        with self.assertRaisesRegex(EventValidationError, "non-negative"):
            validate_event(candidate)

    def test_non_finite_duration_is_rejected(self):
        candidate = _valid_event()
        candidate["duration_seconds"] = float("inf")

        with self.assertRaisesRegex(EventValidationError, "finite"):
            validate_event(candidate)
