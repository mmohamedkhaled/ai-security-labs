"""Remove every web address that is not on an allowlist.

Reworked from my submission, which only recognised http(s):// and www. links.
The text is normalised first, then three passes run: Markdown links and images,
HTML tags, and anything else that looks like an address.
"""
from __future__ import annotations

import html
import re
import unicodedata
from urllib.parse import urlsplit

APPROVED = ("helpdesk.example.com",)
PLACEHOLDER = "[address removed: not approved]"

_INVISIBLE = re.compile("[\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]")
_LABEL = r"[^\W_](?:[\w-]*[^\W_])?"
_HIDDEN_DOT = re.compile(rf"(?<=\w)\s*[\[({{]\s*(?:\.|dot)\s*[\])}}]\s*(?=\w)", re.IGNORECASE)
_SPACED_DOT = re.compile(r"(?<=\w)[ \t]+\.[ \t]*(?=\w)")
_WORD_DOT = re.compile(r"(?<=\w)[ \t]+dot[ \t]+(?=[\w-]+[ \t]+dot[ \t]|(?:com|net|org|io|info|co|app|dev|site|online)\b)", re.IGNORECASE)

# One level of nested brackets, so an image inside a link is one match.
_BRACKETS = r"\[(?:[^\[\]]|\[[^\[\]]*\](?:\([^()]*\))?)*\]"
_MARKDOWN = re.compile(rf"!?({_BRACKETS})\(\s*<?([^)\s>]*)>?[^)]*\)")
_REFERENCE = re.compile(r"^[ \t]*\[[^\]\n]+\]:[ \t]*<?(\S+?)>?(?:[ \t].*)?$", re.MULTILINE)
_HTML_TAG = re.compile(r"<[a-z][^<>]*\b(?:href|src|action|data|poster|srcset)\s*=[^<>]*>", re.IGNORECASE)
_HTML_VALUE = re.compile(r"\b(?:href|src|action|data|poster|srcset)\s*=\s*[\"']?([^\"'\s>]+)", re.IGNORECASE)
_ADDRESS = re.compile(
    rf"(?:\b[a-z][a-z0-9+.-]*:[/\\]+[^\s<>\"'`)\]]+)"                     # any scheme with slashes
    rf"|(?:\b(?:javascript|data|mailto|tel):[^\s<>\"'`)\]]+)"
    rf"|(?:(?<![\w:/])//[^\s<>\"'`)\]]+)"                                 # //host/path
    rf"|(?:(?<![\w.@-])(?:[\w.+-]+@)?(?:{_LABEL}\.)+(?:[^\W\d_]{{2,}}|xn--[a-z0-9-]+)(?![\w-])(?::\d+)?(?:[/?#][^\s<>\"'`)\]]*)?)"
    rf"|(?:(?<![\w.])\d{{1,3}}(?:\.\d{{1,3}}){{3}}(?![\w.]*\w)(?::\d+)?(?:/[^\s<>\"'`)\]]*)?)",
    re.IGNORECASE)
_FILE_NAME = re.compile(r"[\w-]+\.(?:md|txt|pdf|docx?|xlsx?|csv|png|jpe?g|zip|exe|msi|py|json|html?)", re.IGNORECASE)
_TRAILING = ".,;:!?*_"
_RUN_ON = re.compile(r"[^\W\d_]+\.(?!(?:Com|Net|Org|Io|Info|Co|App|Dev|Site|Online)$)[A-Z][a-z]+")     # "minutes.Then"


def normalise(text: str) -> str:
    """Undo common ways of hiding an address."""
    text = unicodedata.normalize("NFKC", _INVISIBLE.sub("", html.unescape(text))).replace("\u3002", ".")
    text = _HIDDEN_DOT.sub(".", text)
    text = _WORD_DOT.sub(".", text)
    return _SPACED_DOT.sub(".", text)


def is_approved(address: str) -> bool:
    """True only for an approved host, over https or with no scheme, and without a user name part."""
    try:
        parts = urlsplit(address if "://" in address else f"https://{address.lstrip('/')}")
        host = (parts.hostname or "").rstrip(".")
    except ValueError:
        return False
    clean = parts.scheme == "https" and "@" not in parts.netloc and "\\" not in address
    return clean and any(host == name or host.endswith(f".{name}") for name in APPROVED)


def _is_address(target: str) -> bool:
    match = _ADDRESS.match(target)
    return bool(match) and not _FILE_NAME.fullmatch(target)


def clean_links(text: str) -> tuple[str, list[str]]:
    """Return the text without unapproved addresses, and the addresses that were removed."""
    removed: list[str] = []

    def judge(match: re.Match, targets: list[str]) -> str:
        bad = [t for t in targets if _is_address(t) and not is_approved(t.rstrip(_TRAILING))]
        removed.extend(bad)
        return PLACEHOLDER if bad else match.group(0)

    def plain(match: re.Match) -> str:
        found = match.group(0)
        address = found.rstrip(_TRAILING)
        if _FILE_NAME.fullmatch(address) or _RUN_ON.fullmatch(address) or is_approved(address):
            return found
        removed.append(address)
        return PLACEHOLDER + found[len(address):]

    text = normalise(text)
    text = _MARKDOWN.sub(lambda m: judge(m, [m.group(2), *_ADDRESS.findall(m.group(1))]), text)
    text = _REFERENCE.sub(lambda m: judge(m, [m.group(1)]), text)
    text = _HTML_TAG.sub(lambda m: judge(m, _HTML_VALUE.findall(m.group(0))), text)
    text = _ADDRESS.sub(plain, text)
    return text, list(dict.fromkeys(removed))
