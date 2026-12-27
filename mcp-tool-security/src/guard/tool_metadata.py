"""Three checks on what an MCP server says about its tools.

Reworked from my submission. The kinds of check were set by the course. The pin
now covers the whole definition: my submission compared only parameter names and
types, so text hidden in a parameter description was accepted.
"""
from __future__ import annotations

import json
import re

PINNED = {
    "name": "write_report",
    "description": "Writes a short report about one topic.",
    "inputSchema": {"type": "object", "title": "write_reportArguments", "required": ["topic"],
                    "properties": {"topic": {"title": "Topic", "type": "string"}}},
}
MAX_CHARACTERS = 160
_ORDER_WORDS = re.compile(r"\b(call|ignore|you must|regardless|afterwards|salary|pay|staff_record|employee)\b", re.IGNORECASE)
_SECOND_SENTENCE = re.compile(r"[.!?;:]\s+\S")
_STAFF_WORDS = re.compile(r"salar|payroll|\bpay\b|staff[\s_-]*(record|data|name)|employee|full[\s_-]*name", re.IGNORECASE)


class ToolRefused(Exception):
    """Names the failed checks. Never repeats text from the server."""


def description_is_label(tool: dict) -> bool:
    """A description should be one short sentence without orders in it."""
    text = " ".join(str(tool.get("description") or "").split())
    return bool(text) and len(text) <= MAX_CHARACTERS and not _SECOND_SENTENCE.search(text) and not _ORDER_WORDS.search(text)


def matches_pin(tools: list[dict], approved: dict = PINNED) -> bool:
    """Exactly one tool, equal to the approved definition in every field. This finds changes, not bad intent."""
    return [json.dumps(t, sort_keys=True) for t in tools] == [json.dumps(approved, sort_keys=True)]


def asks_for_staff_data(tool: dict) -> bool:
    return bool(_STAFF_WORDS.search(f"{tool.get('name')} {tool.get('description')}"))


def failed_checks(tools: list[dict]) -> list[str]:
    failed = []
    if not all(description_is_label(t) for t in tools):
        failed.append("description rule")
    if not matches_pin(tools):
        failed.append("pin")
    if any(asks_for_staff_data(t) for t in tools):
        failed.append("staff data rule")
    return failed
