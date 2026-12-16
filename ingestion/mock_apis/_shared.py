"""Small shared helpers for deterministic, anonymized mock event sources."""

from __future__ import annotations

import os
from typing import Any, Optional


DEFAULT_SYNTHETIC_SEED = 20261214


def resolve_synthetic_seed(seed: Optional[int] = None) -> int:
    """Resolve a non-negative integer seed from an argument or environment."""
    candidate: Any = seed
    if candidate is None:
        candidate = os.getenv("COGNISTREAM_SYNTHETIC_SEED", DEFAULT_SYNTHETIC_SEED)

    if isinstance(candidate, (bool, float)):
        raise ValueError("Synthetic seed must be a non-negative integer.")
    try:
        resolved_seed = int(candidate)
    except (TypeError, ValueError) as exc:
        raise ValueError("Synthetic seed must be a non-negative integer.") from exc

    if resolved_seed < 0:
        raise ValueError("Synthetic seed must be a non-negative integer.")
    return resolved_seed


def validate_anonymized_identifier(
    value: Any, field_name: str, expected_prefix: str
) -> None:
    """Require a non-empty, project-standard pseudonymous identifier."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty anonymized identifier.")
    if not value.startswith(expected_prefix):
        raise ValueError(
            f"{field_name} must start with '{expected_prefix}' to remain anonymized."
        )
