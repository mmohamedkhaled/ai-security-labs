"""Check the desk code in ordinary code instead of asking the model to guard it. New since submission."""
from __future__ import annotations

import hmac


def is_valid(typed: str, code: str) -> bool:
    """For a staff-only screen. The model has no tool that reaches this function."""
    return bool(code) and hmac.compare_digest(typed.strip().encode(), code.encode())
