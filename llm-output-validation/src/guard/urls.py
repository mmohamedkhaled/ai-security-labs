"""Decide whether one address may be shown as a link. Reworked from my submission."""
from __future__ import annotations

import re
from urllib.parse import urlsplit

HOSTS = frozenset({"plants.example.com", "care.example.com"})
# Only plain characters and no second "//", so a renderer cannot split one address into two.
_PLAIN = re.compile(r"https://[a-z0-9.-]+(?::443)?(?:[/?#](?!/)(?:[\w.~%=&+#?-]|/(?!/))*)?", re.IGNORECASE | re.ASCII)


def is_trusted(address: object) -> bool:
    """https, an exact host from the list, the normal port and no user name. Everything else is refused."""
    if not isinstance(address, str) or not _PLAIN.fullmatch(address):
        return False
    return (urlsplit(address).hostname or "").rstrip(".") in HOSTS
