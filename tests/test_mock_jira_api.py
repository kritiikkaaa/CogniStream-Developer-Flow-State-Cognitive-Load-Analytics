"""Tests for the deterministic synthetic Jira mock API."""

import os
import unittest
from unittest.mock import patch

from ingestion.mock_apis.jira import MockJiraAPI


class MockJiraAPITests(unittest.TestCase):
    """Verify reproducibility, ticket coverage, and safe state transitions."""

    def test_same_seed_produces_identical_events(self):
        first = MockJiraAPI(seed=42).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )
        second = MockJiraAPI(seed=42).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )

        self.assertEqual(first, second)

    def test_different_seed_changes_the_synthetic_scenario(self):
        first = MockJiraAPI(seed=42).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )
        second = MockJiraAPI(seed=43).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )

        self.assertNotEqual(first, second)

    def test_mock_covers_ticket_start_transition_and_completion(self):
        events = MockJiraAPI(seed=20261214).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )

        self.assertEqual(
            [event["type"] for event in events],
            ["TicketStartedEvent", "TicketTransitionEvent", "TicketCompletedEvent"],
        )
        self.assertTrue(all(event["synthetic"] for event in events))

    def test_ticket_completion_enters_done_without_ticket_description(self):
        completion = MockJiraAPI(seed=20261214).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )[-1]

        self.assertEqual(completion["payload"]["to_status"], "done")
        self.assertNotIn("description", completion["ticket"])

    def test_environment_seed_is_used_when_no_seed_argument_is_supplied(self):
        with patch.dict(os.environ, {"COGNISTREAM_SYNTHETIC_SEED": "73"}):
            api = MockJiraAPI()

        self.assertEqual(api.seed, 73)

    def test_non_anonymized_identifier_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "developer_id must start"):
            MockJiraAPI(seed=1).fetch_events(
                "real-person", "team_alpha", "proj_cognistream"
            )
