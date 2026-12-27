"""Secrets come from the environment, and errors never describe them. Reworked from my submission."""
from __future__ import annotations

from collections.abc import Mapping

NEEDED = ("DIRECTORY_KEY", "DIRECTORY_URL")
BAD_EMAIL = "Error: this is not a valid email address."


def load(environment: Mapping[str, str]) -> dict[str, str]:
    """Fail at startup when a value is missing. The message holds names only."""
    values = {name: environment.get(name, "").strip() for name in NEEDED}
    missing = [name for name, value in values.items() if not value]
    if missing:
        raise RuntimeError(f"Missing settings: {', '.join(missing)}")
    return values
