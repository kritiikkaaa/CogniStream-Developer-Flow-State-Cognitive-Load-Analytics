"""Tests for the Day 3 in-memory GitHub extraction adapter."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from ingestion.extractors.github import GitHubExtractionError, GitHubExtractor
from ingestion.mock_apis.github import MockGitHubAPI


FIXTURE_PATH = Path(__file__).resolve().parents[1] / "data" / "fixtures" / "github_events.json"


class StaticGitHubClient:
    """Simple fixture-backed client used to test the extractor boundary."""

    def __init__(self, events):
        self._events = events

    def fetch_events(self, developer_id, team_id, project_id):
        return self._events


class FailingGitHubClient:
    """Client double that demonstrates extractor error handling."""

    def fetch_events(self, developer_id, team_id, project_id):
        raise RuntimeError("simulated client failure")


def _load_fixture_events():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)
    return fixture["events"]


class GitHubExtractorTests(unittest.TestCase):
    """Validate raw safety checks without doing normalization or persistence."""

    def test_extracts_mock_api_events_without_normalizing_them(self):
        extractor = GitHubExtractor(MockGitHubAPI(seed=20261214))

        events = extractor.extract("dev_001", "team_alpha", "proj_cognistream")

        self.assertEqual(len(events), 3)
        self.assertIn("payload", events[0])
        self.assertNotIn("event_timestamp", events[0])

    def test_fixture_events_are_accepted_and_returned_as_a_deep_copy(self):
        fixture_events = _load_fixture_events()
        extractor = GitHubExtractor(StaticGitHubClient(fixture_events))

        events = extractor.extract("dev_001", "team_alpha", "proj_cognistream")
        events[0]["payload"]["size"] = 99

        self.assertEqual(fixture_events[0]["payload"]["size"], 2)

    def test_sensitive_raw_field_is_rejected(self):
        unsafe_event = deepcopy(_load_fixture_events()[0])
        unsafe_event["payload"]["message"] = "Private commit message"
        extractor = GitHubExtractor(StaticGitHubClient([unsafe_event]))

        with self.assertRaisesRegex(GitHubExtractionError, "prohibited sensitive"):
            extractor.extract("dev_001", "team_alpha", "proj_cognistream")

    def test_missing_required_raw_field_is_rejected(self):
        incomplete_event = deepcopy(_load_fixture_events()[0])
        incomplete_event.pop("created_at")
        extractor = GitHubExtractor(StaticGitHubClient([incomplete_event]))

        with self.assertRaisesRegex(GitHubExtractionError, "missing: created_at"):
            extractor.extract("dev_001", "team_alpha", "proj_cognistream")

    def test_client_failure_is_wrapped_in_a_clear_extraction_error(self):
        extractor = GitHubExtractor(FailingGitHubClient())

        with self.assertRaisesRegex(GitHubExtractionError, "Unable to fetch"):
            extractor.extract("dev_001", "team_alpha", "proj_cognistream")

    def test_non_anonymized_request_identifier_is_rejected_before_fetch(self):
        extractor = GitHubExtractor(MockGitHubAPI(seed=1))

        with self.assertRaisesRegex(GitHubExtractionError, "developer_id must start"):
            extractor.extract("person_name", "team_alpha", "proj_cognistream")
