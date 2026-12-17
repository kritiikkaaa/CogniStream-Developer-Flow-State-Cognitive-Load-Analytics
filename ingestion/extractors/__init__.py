"""Source-specific extraction adapters."""

from ingestion.extractors.activitywatch import (
    ActivityWatchExtractionError,
    ActivityWatchExtractor,
)
from ingestion.extractors.github import GitHubExtractionError, GitHubExtractor
from ingestion.extractors.jira import JiraExtractionError, JiraExtractor
from ingestion.extractors.slack import SlackExtractionError, SlackExtractor

__all__ = [
    "ActivityWatchExtractionError",
    "ActivityWatchExtractor",
    "GitHubExtractionError",
    "GitHubExtractor",
    "JiraExtractionError",
    "JiraExtractor",
    "SlackExtractionError",
    "SlackExtractor",
]
