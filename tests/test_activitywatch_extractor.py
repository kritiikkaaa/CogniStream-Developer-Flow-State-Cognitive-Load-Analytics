"""Tests for the Day 5 in-memory Activity Watch extraction adapter."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from ingestion.extractors.activitywatch import (
    ActivityWatchExtractionError,
    ActivityWatchExtractor,
)
from ingestion.mock_apis.activitywatch import MockActivityWatchAPI


FIXTURE_PATH = (
    Path(__file__).resolve().parents[1] / "data" / "fixtures" / "activitywatch_events.json"
)


class StaticActivityWatchClient:
    """Simple fixture-backed client used to test the extractor boundary."""

    def __init__(self, events):
        self._events = events

    def fetch_events(self, developer_id, team_id, project_id):
        return self._events


class FailingActivityWatchClient:
    """Client double that demonstrates extractor error handling."""

    def fetch_events(self, developer_id, team_id, project_id):
        raise RuntimeError("simulated client failure")


def _load_fixture_events():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)
    return fixture["events"]


class ActivityWatchExtractorTests(unittest.TestCase):
    """Validate raw safety checks without persistence or normalization."""

    def test_extracts_mock_api_events_without_normalizing_them(self):
        extractor = ActivityWatchExtractor(MockActivityWatchAPI(seed=20261214))

        events = extractor.extract("dev_001", "team_alpha", "proj_cognistream")

        self.assertEqual(len(events), 3)
        self.assertIn("duration_seconds", events[0])
        self.assertNotIn("event_timestamp", events[0])

    def test_fixture_events_are_accepted_and_returned_as_a_deep_copy(self):
        fixture_events = _load_fixture_events()
        extractor = ActivityWatchExtractor(StaticActivityWatchClient(fixture_events))

        events = extractor.extract("dev_001", "team_alpha", "proj_cognistream")
        events[0]["payload"]["editor"] = "other"

        self.assertEqual(fixture_events[0]["payload"]["editor"], "vscode")

    def test_sensitive_file_path_is_rejected(self):
        unsafe_event = deepcopy(_load_fixture_events()[0])
        unsafe_event["payload"]["file_path"] = "/private/project/main.py"
        extractor = ActivityWatchExtractor(StaticActivityWatchClient([unsafe_event]))

        with self.assertRaisesRegex(ActivityWatchExtractionError, "prohibited sensitive"):
            extractor.extract("dev_001", "team_alpha", "proj_cognistream")

    def test_negative_duration_is_rejected(self):
        invalid_event = deepcopy(_load_fixture_events()[0])
        invalid_event["duration_seconds"] = -1
        extractor = ActivityWatchExtractor(StaticActivityWatchClient([invalid_event]))

        with self.assertRaisesRegex(ActivityWatchExtractionError, "finite and non-negative"):
            extractor.extract("dev_001", "team_alpha", "proj_cognistream")

    def test_client_failure_is_wrapped_in_a_clear_extraction_error(self):
        extractor = ActivityWatchExtractor(FailingActivityWatchClient())

        with self.assertRaisesRegex(ActivityWatchExtractionError, "Unable to fetch"):
            extractor.extract("dev_001", "team_alpha", "proj_cognistream")

    def test_non_anonymized_request_identifier_is_rejected_before_fetch(self):
        extractor = ActivityWatchExtractor(MockActivityWatchAPI(seed=1))

        with self.assertRaisesRegex(ActivityWatchExtractionError, "developer_id must start"):
            extractor.extract("person_name", "team_alpha", "proj_cognistream")
