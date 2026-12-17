"""Tests for the Day 5 in-memory Jira extraction adapter."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from ingestion.extractors.jira import JiraExtractionError, JiraExtractor
from ingestion.mock_apis.jira import MockJiraAPI


FIXTURE_PATH = Path(__file__).resolve().parents[1] / "data" / "fixtures" / "jira_events.json"


class StaticJiraClient:
    """Simple fixture-backed client used to test the extractor boundary."""

    def __init__(self, events):
        self._events = events

    def fetch_events(self, developer_id, team_id, project_id):
        return self._events


class FailingJiraClient:
    """Client double that demonstrates extractor error handling."""

    def fetch_events(self, developer_id, team_id, project_id):
        raise RuntimeError("simulated client failure")


def _load_fixture_events():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)
    return fixture["events"]


class JiraExtractorTests(unittest.TestCase):
    """Validate raw safety checks without persistence or normalization."""

    def test_extracts_mock_api_events_without_normalizing_them(self):
        extractor = JiraExtractor(MockJiraAPI(seed=20261214))

        events = extractor.extract("dev_001", "team_alpha", "proj_cognistream")

        self.assertEqual(len(events), 3)
        self.assertIn("ticket", events[0])
        self.assertNotIn("event_timestamp", events[0])

    def test_fixture_events_are_accepted_and_returned_as_a_deep_copy(self):
        fixture_events = _load_fixture_events()
        extractor = JiraExtractor(StaticJiraClient(fixture_events))

        events = extractor.extract("dev_001", "team_alpha", "proj_cognistream")
        events[0]["payload"]["to_status"] = "other"

        self.assertEqual(fixture_events[0]["payload"]["to_status"], "in_progress")

    def test_sensitive_ticket_description_is_rejected(self):
        unsafe_event = deepcopy(_load_fixture_events()[0])
        unsafe_event["ticket"]["description"] = "Private ticket details"
        extractor = JiraExtractor(StaticJiraClient([unsafe_event]))

        with self.assertRaisesRegex(JiraExtractionError, "prohibited sensitive"):
            extractor.extract("dev_001", "team_alpha", "proj_cognistream")

    def test_invalid_completion_status_is_rejected(self):
        invalid_event = deepcopy(_load_fixture_events()[-1])
        invalid_event["payload"]["to_status"] = "in_review"
        extractor = JiraExtractor(StaticJiraClient([invalid_event]))

        with self.assertRaisesRegex(JiraExtractionError, "completion event must enter done"):
            extractor.extract("dev_001", "team_alpha", "proj_cognistream")

    def test_client_failure_is_wrapped_in_a_clear_extraction_error(self):
        extractor = JiraExtractor(FailingJiraClient())

        with self.assertRaisesRegex(JiraExtractionError, "Unable to fetch"):
            extractor.extract("dev_001", "team_alpha", "proj_cognistream")

    def test_non_anonymized_request_identifier_is_rejected_before_fetch(self):
        extractor = JiraExtractor(MockJiraAPI(seed=1))

        with self.assertRaisesRegex(JiraExtractionError, "developer_id must start"):
            extractor.extract("person_name", "team_alpha", "proj_cognistream")
