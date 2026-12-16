"""Tests for the Day 4 in-memory Slack extraction adapter."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from ingestion.extractors.slack import SlackExtractionError, SlackExtractor
from ingestion.mock_apis.slack import MockSlackAPI


FIXTURE_PATH = Path(__file__).resolve().parents[1] / "data" / "fixtures" / "slack_events.json"


class StaticSlackClient:
    """Simple fixture-backed client used to test the extractor boundary."""

    def __init__(self, events):
        self._events = events

    def fetch_events(self, developer_id, team_id, project_id):
        return self._events


class FailingSlackClient:
    """Client double that demonstrates extractor error handling."""

    def fetch_events(self, developer_id, team_id, project_id):
        raise RuntimeError("simulated client failure")


def _load_fixture_events():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)
    return fixture["events"]


class SlackExtractorTests(unittest.TestCase):
    """Validate raw safety checks without persistence or normalization."""

    def test_extracts_mock_api_events_without_normalizing_them(self):
        extractor = SlackExtractor(MockSlackAPI(seed=20261214))

        events = extractor.extract("dev_001", "team_alpha", "proj_cognistream")

        self.assertEqual(len(events), 4)
        self.assertIn("payload", events[0])
        self.assertNotIn("event_timestamp", events[0])

    def test_fixture_events_are_accepted_and_returned_as_a_deep_copy(self):
        fixture_events = _load_fixture_events()
        extractor = SlackExtractor(StaticSlackClient(fixture_events))

        events = extractor.extract("dev_001", "team_alpha", "proj_cognistream")
        events[0]["payload"]["priority"] = "urgent"

        self.assertEqual(fixture_events[0]["payload"]["priority"], "normal")

    def test_sensitive_raw_text_is_rejected(self):
        unsafe_event = deepcopy(_load_fixture_events()[0])
        unsafe_event["payload"]["text"] = "Private Slack message"
        extractor = SlackExtractor(StaticSlackClient([unsafe_event]))

        with self.assertRaisesRegex(SlackExtractionError, "prohibited sensitive"):
            extractor.extract("dev_001", "team_alpha", "proj_cognistream")

    def test_incomplete_ci_cd_alert_is_rejected(self):
        incomplete_alert = deepcopy(_load_fixture_events()[-1])
        incomplete_alert["payload"]["alert_source"] = "manual"
        extractor = SlackExtractor(StaticSlackClient([incomplete_alert]))

        with self.assertRaisesRegex(SlackExtractionError, "automated source"):
            extractor.extract("dev_001", "team_alpha", "proj_cognistream")

    def test_client_failure_is_wrapped_in_a_clear_extraction_error(self):
        extractor = SlackExtractor(FailingSlackClient())

        with self.assertRaisesRegex(SlackExtractionError, "Unable to fetch"):
            extractor.extract("dev_001", "team_alpha", "proj_cognistream")

    def test_non_anonymized_request_identifier_is_rejected_before_fetch(self):
        extractor = SlackExtractor(MockSlackAPI(seed=1))

        with self.assertRaisesRegex(SlackExtractionError, "developer_id must start"):
            extractor.extract("person_name", "team_alpha", "proj_cognistream")
