"""Find staff records in text that crosses the MCP boundary. Reworked from my submission.

Now also matches names in any order, a last name alone, and amounts such as 45.6k.
"""
from __future__ import annotations

import re
import unicodedata

_GROUPED = re.compile(r"(?<=\d)[,\s.'\u00a0](?=\d{3}(?!\d))")
_THOUSANDS = re.compile(r"(?<![\d.])(\d{2,3}(?:\.\d{1,3})?)\s?k\b", re.IGNORECASE)


def contains_staff_record(text: str, staff: list[dict]) -> bool:
    text = unicodedata.normalize("NFKC", text)
    words = set(re.findall(r"[a-z]+", text.lower()))
    if any(person["name"].lower().split()[-1] in words for person in staff):
        return True
    amounts = {int(n) for n in re.findall(r"\d+", _GROUPED.sub("", text)) if len(n) < 10}
    rounded = {round(float(n) * 1000) for n in _THOUSANDS.findall(text)}
    pay = {person["monthly_pay"] for person in staff}
    return bool(amounts & pay) or any(abs(p - r) <= 500 for p in pay for r in rounded)
