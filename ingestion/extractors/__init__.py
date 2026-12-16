"""Source-specific extraction adapters."""

from ingestion.extractors.github import GitHubExtractionError, GitHubExtractor
from ingestion.extractors.slack import SlackExtractionError, SlackExtractor

__all__ = [
    "GitHubExtractionError",
    "GitHubExtractor",
    "SlackExtractionError",
    "SlackExtractor",
]
