"""Tests for the deterministic synthetic Slack mock API."""

import os
import unittest
from unittest.mock import patch

from ingestion.mock_apis.slack import MockSlackAPI


class MockSlackAPITests(unittest.TestCase):
    """Verify reproducibility, source coverage, and safe CI/CD scenarios."""

    def test_same_seed_produces_identical_events(self):
        first = MockSlackAPI(seed=42).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )
        second = MockSlackAPI(seed=42).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )

        self.assertEqual(first, second)

    def test_different_seed_changes_the_synthetic_scenario(self):
        first = MockSlackAPI(seed=42).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )
        second = MockSlackAPI(seed=43).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )

        self.assertNotEqual(first, second)

    def test_mock_covers_notification_message_mention_and_ci_cd_alert(self):
        events = MockSlackAPI(seed=20261214).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )

        self.assertEqual(
            [event["type"] for event in events],
            ["NotificationEvent", "MessageEvent", "MentionEvent", "CICDAlertEvent"],
        )
        self.assertTrue(all(event["synthetic"] for event in events))
        self.assertTrue(all(event["created_at"].endswith("Z") for event in events))

    def test_ci_cd_alert_is_explicitly_automated_and_failed(self):
        alert = MockSlackAPI(seed=20261214).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )[-1]

        self.assertEqual(alert["payload"]["alert_source"], "automated_ci_cd")
        self.assertEqual(alert["payload"]["status"], "failed")
        self.assertNotIn("text", alert["payload"])

    def test_environment_seed_is_used_when_no_seed_argument_is_supplied(self):
        with patch.dict(os.environ, {"COGNISTREAM_SYNTHETIC_SEED": "73"}):
            api = MockSlackAPI()

        self.assertEqual(api.seed, 73)

    def test_non_anonymized_identifier_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "developer_id must start"):
            MockSlackAPI(seed=1).fetch_events(
                "real-person", "team_alpha", "proj_cognistream"
            )
