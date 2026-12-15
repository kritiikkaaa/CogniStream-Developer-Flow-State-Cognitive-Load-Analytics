"""Tests for the deterministic synthetic GitHub mock API."""

import os
import unittest
from unittest.mock import patch

from ingestion.mock_apis.github import MockGitHubAPI, resolve_synthetic_seed


class MockGitHubAPITests(unittest.TestCase):
    """Verify reproducibility, source coverage, and privacy-safe identifiers."""

    def test_same_seed_produces_identical_events(self):
        first = MockGitHubAPI(seed=42).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )
        second = MockGitHubAPI(seed=42).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )

        self.assertEqual(first, second)

    def test_different_seed_changes_the_synthetic_scenario(self):
        first = MockGitHubAPI(seed=42).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )
        second = MockGitHubAPI(seed=43).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )

        self.assertNotEqual(first, second)

    def test_mock_covers_commit_pull_request_and_repository_activity(self):
        events = MockGitHubAPI(seed=20261214).fetch_events(
            "dev_001", "team_alpha", "proj_cognistream"
        )

        self.assertEqual(
            [event["type"] for event in events],
            ["PushEvent", "PullRequestEvent", "RepositoryActivityEvent"],
        )
        self.assertTrue(all(event["synthetic"] for event in events))
        self.assertTrue(all(event["created_at"].endswith("Z") for event in events))

    def test_environment_seed_is_used_when_no_seed_argument_is_supplied(self):
        with patch.dict(os.environ, {"COGNISTREAM_SYNTHETIC_SEED": "73"}):
            api = MockGitHubAPI()

        self.assertEqual(api.seed, 73)

    def test_invalid_seed_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-negative"):
            resolve_synthetic_seed(-1)

    def test_non_integer_seed_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-negative"):
            resolve_synthetic_seed(1.5)

    def test_non_anonymized_identifier_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "developer_id must start"):
            MockGitHubAPI(seed=1).fetch_events(
                "real-person", "team_alpha", "proj_cognistream"
            )
