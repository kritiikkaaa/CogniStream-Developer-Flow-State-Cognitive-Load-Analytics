"""Tests for Day 6 synthetic raw-event extraction and JSON storage."""

from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ingestion.raw_ingestion import (
    RawIngestionError,
    SUPPORTED_SOURCES,
    extract_raw_events,
    ingest_source_to_raw_json,
    sanitize_run_id,
    summarize_raw_outputs,
    write_raw_event_batch,
)


class RawIngestionTests(unittest.TestCase):
    """Validate raw envelopes without performing transformations or database loads."""

    def test_extracts_expected_synthetic_event_counts_for_all_sources(self):
        event_counts = {
            source: len(extract_raw_events(source, seed=20261214))
            for source in SUPPORTED_SOURCES
        }

        self.assertEqual(
            event_counts,
            {"github": 3, "slack": 4, "vscode_activitywatch": 3, "jira": 3},
        )

    def test_write_raw_event_batch_creates_a_source_envelope(self):
        events = extract_raw_events("github", seed=20261214)
        with TemporaryDirectory() as temporary_directory:
            output_path = write_raw_event_batch(
                source="github",
                events=events,
                run_id="manual__2026-12-18T04:00:00+00:00",
                output_root=Path(temporary_directory),
                extracted_at=datetime(2026, 12, 18, 4, 0, tzinfo=timezone.utc),
            )
            envelope = json.loads(output_path.read_text(encoding="utf-8"))

        self.assertEqual(envelope["source"], "github")
        self.assertEqual(envelope["event_count"], 3)
        self.assertTrue(envelope["synthetic"])
        self.assertEqual(envelope["extracted_at"], "2026-12-18T04:00:00Z")

    def test_ingest_source_to_raw_json_writes_a_safe_run_directory(self):
        with TemporaryDirectory() as temporary_directory:
            output_path = Path(
                ingest_source_to_raw_json(
                    source="slack",
                    run_id="manual__2026-12-18T04:00:00+00:00",
                    output_root=Path(temporary_directory),
                    seed=20261214,
                )
            )

            self.assertTrue(output_path.is_file())
            self.assertEqual(output_path.parent.name, "manual__2026-12-18T04_00_00_00_00")
            self.assertEqual(output_path.name, "slack.json")

    def test_invalid_source_is_rejected(self):
        with self.assertRaisesRegex(RawIngestionError, "Unsupported source"):
            extract_raw_events("calendar")

    def test_run_id_is_sanitized_and_summary_is_json_serializable(self):
        summary = summarize_raw_outputs(
            ["/tmp/github.json", "/tmp/slack.json"],
            "manual__2026-12-18T04:00:00+00:00",
        )

        self.assertEqual(
            sanitize_run_id("manual__2026-12-18T04:00:00+00:00"),
            "manual__2026-12-18T04_00_00_00_00",
        )
        self.assertEqual(summary["source_count"], 2)
        json.dumps(summary, allow_nan=False)

    def test_non_serializable_raw_event_is_rejected(self):
        with TemporaryDirectory() as temporary_directory:
            with self.assertRaisesRegex(RawIngestionError, "JSON serializable"):
                write_raw_event_batch(
                    source="github",
                    events=[{"invalid": {1, 2, 3}}],
                    run_id="manual_run",
                    output_root=Path(temporary_directory),
                )
