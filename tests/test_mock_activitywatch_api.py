"""Tests for the deterministic synthetic VSCode Activity Watch mock API."""

import os
import unittest
from unittest.mock import patch

from ingestion.mock_apis.activitywatch import MockActivityWatchAPI


class MockActivityWatchAPITests(unittest.TestCase):
    """Verify reproducibility, source coverage, and privacy-safe activity data."""

    def test_same_seed_produces_identical_events(self):
        first = MockActivityWatchAPI(seed=42).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )
        second = MockActivityWatchAPI(seed=42).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )

        self.assertEqual(first, second)

    def test_different_seed_changes_the_synthetic_scenario(self):
        first = MockActivityWatchAPI(seed=42).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )
        second = MockActivityWatchAPI(seed=43).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )

        self.assertNotEqual(first, second)

    def test_mock_covers_coding_idle_and_application_switching(self):
        events = MockActivityWatchAPI(seed=20261214).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )

        self.assertEqual(
            [event["type"] for event in events],
            ["CodingSessionEvent", "IdleEvent", "ApplicationSwitchEvent"],
        )
        self.assertTrue(all(event["synthetic"] for event in events))

    def test_coding_session_uses_duration_without_file_or_keystroke_data(self):
        coding_session = MockActivityWatchAPI(seed=20261214).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )[0]

        self.assertGreaterEqual(coding_session["duration_seconds"], 5_400)
        self.assertNotIn("file_path", coding_session["payload"])
        self.assertNotIn("keystrokes", coding_session["payload"])

    def test_environment_seed_is_used_when_no_seed_argument_is_supplied(self):
        with patch.dict(os.environ, {"COGNISTREAM_SYNTHETIC_SEED": "73"}):
            api = MockActivityWatchAPI()

        self.assertEqual(api.seed, 73)

    def test_non_anonymized_identifier_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "developer_id must start"):
            MockActivityWatchAPI(seed=1).fetch_events(
                "real-person", "team_alpha", "proj_cognistream"
            )
