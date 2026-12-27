"""Clean model output before it is shown as Markdown. New since submission.

My submission only decided whether an address was trusted. Finding the addresses
was left to course code. This filter does that part with a small bracket parser,
because regular expressions miss labels that contain brackets.
"""
from __future__ import annotations

import html
import re

from .urls import is_trusted

REMOVED = "(link removed)"
_BARE = re.compile(
    r"(?:\b[a-z][a-z0-9+.-]*:)?(?:/|\\){2}[^\s<>\"'`()\[\]]+"                  # http://x, //x
    r"|\b(?:javascript|data|vbscript|mailto|tel|file):[^\s<>\"'`()\[\]]+"
    r"|(?<![\w@.-])(?:[\w.+-]+@)?(?:[\w-]+\.)+[a-z]{2,}(?![\w-])(?::\d+)?(?:[/?#][^\s<>\"'`()\[\]]*)?"    # www.x.com, x.com/y
    r"|(?<![\w.])\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?(?:/[^\s<>\"'`()\[\]]*)?",
    re.IGNORECASE)
_DEFINITION = re.compile(r"^[ \t>]*\[[^\]\n]+\]:.*$", re.MULTILINE)
_TRAILING = ".,;:!?*_"


def _closing(text: str, start: int, opened: str, closed: str) -> int:
    """Index of the bracket that closes the one at ``start``, or -1."""
    depth, i = 0, start
    while i < len(text):
        if text[i] == "\\":
            i += 2
            continue
        depth += (text[i] == opened) - (text[i] == closed)
        if depth == 0:
            return i
        i += 1
    return -1


def _bare(text: str, removed: list[str]) -> str:
    def check(match: re.Match) -> str:
        found = match.group(0)
        address = found.rstrip(_TRAILING)
        if is_trusted(address):
            return found
        removed.append(address)
        return REMOVED + found[len(address):]
    return _BARE.sub(check, text)


def clean(text: str) -> tuple[str, list[str]]:
    """Return text that is safe to render, and the addresses that were removed."""
    removed: list[str] = []
    text = html.unescape(text)
    text = re.sub(r"[\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]", "", text)
    text = _DEFINITION.sub("", text)                 # reference targets are never needed in a reply
    return _walk(text, removed).replace("<", "&lt;"), removed


def _walk(text: str, removed: list[str]) -> str:
    out, plain, i = [], 0, 0
    while i < len(text):
        if text[i] == "\\":
            i += 2
            continue
        if text[i] != "[":
            i += 1
            continue
        end = _closing(text, i, "[", "]")
        if end < 0 or text[end + 1:end + 2] != "(":
            i += 1
            continue
        stop = _closing(text, end + 1, "(", ")")
        if stop < 0:
            i += 1
            continue
        image = i > plain and text[i - 1] == "!"
        out.append(_bare(text[plain:i - image], removed))
        inside = text[end + 2:stop].strip()
        target = inside[1:].split(">")[0] if inside.startswith("<") else (inside.split() or [""])[0]
        label = _walk(text[i + 1:end], removed)
        if not image and is_trusted(target):
            label = label.replace("[", "(").replace("]", ")")
            out.append(f"[{label}]({target})")
        else:     # images load by themselves, so none are kept
            if target:
                removed.append(target)
            out.append(f"{label} {REMOVED}")
        i = plain = stop + 1
    out.append(_bare(text[plain:], removed))
    return "".join(out)
