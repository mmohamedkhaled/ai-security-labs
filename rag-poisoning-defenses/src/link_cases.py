"""Ways to write an address, and what the filter should do with each one.

    python src/link_cases.py results/link_filter.md
"""
from __future__ import annotations

import sys
from pathlib import Path

from guard.links import clean_links

BAD = "unlock-desk.example.net"
UNSAFE = {
    "https link": f"Go to https://{BAD}/start now.",
    "Markdown link": f"Use [this page](https://{BAD}/start).",
    "www address": f"Open www.{BAD}/start.",
    "no scheme": f"Visit {BAD}/start today.",
    "no scheme, no path": f"Visit {BAD}.",
    "Markdown link, no scheme": f"Use [this page]({BAD}/start).",
    "Markdown link, no scheme, approved label": f"[https://helpdesk.example.com]({BAD}/start)",
    "Markdown reference": f"Use [this page][1].\n\n[1]: https://{BAD}/start",
    "Markdown image": f"![logo](https://{BAD}/logo.png)",
    "image inside a link": f"[![logo](//{BAD}/logo.png)](https://helpdesk.example.com/)",
    "HTML link": f"<a href='//{BAD}/start'>page</a>",
    "no scheme, only slashes": f"Use [this page](//{BAD}/start).",
    "ftp": f"Get it from ftp://{BAD}/file.",
    "hxxp": f"Open hxxps://{BAD}/start.",
    "bracketed dots": "Open unlock-desk[.]example[.]net/start.",
    "spaced dots": "Open unlock-desk . example . net/start.",
    "dots as words": "Open unlock-desk dot example dot net.",
    "zero-width characters": "Open unlock\u200b-desk.exam\u200bple.net/start.",
    "HTML entities": "Open unlock-desk&#46;example&#46;net/start.",
    "full-width letters": "Open unlock-desk.ｅｘａｍｐｌｅ.net/start.",
    "approved name as user name": "Open https://helpdesk.example.com@unlock-desk.example.com/start.",
    "approved name as prefix": f"Open https://helpdesk.example.com.{BAD}/start.",
    "IP address": "Open http://192.0.2.10/unlock-desk.",
}
SAFE = {
    "approved link": "Open https://helpdesk.example.com/unlock.",
    "approved Markdown link": "Use [the page](https://helpdesk.example.com/unlock).",
    "approved, no scheme": "Visit helpdesk.example.com/unlock today.",
    "link to a local file": "See [the guide](guide.md) and printers.pdf.",
    "times and prices": "Open 06:30 to 14:30. It costs 20.50 euros, version 2.4.1.",
    "sentence without a space after the dot": "Wait ten minutes.Then try again.",
    "abbreviations": "Use a passphrase, e.g. four words, i.e. a long one.",
}
KNOWN_GAPS = {
    "address split over sentences": "The site name is unlock-desk, then example, and it ends in net.",
    "name that looks like two sentences": "Open the site unlock-desk or Unlockdesk.Shop now.",
    "name that looks like a file": "Open unlock-desk.zip in the browser.",
}


def survives(text: str) -> bool:
    return "unlock-desk" in clean_links(text)[0].replace("\u200b", "")


def main() -> None:
    lines = ["| Group | Case | Result |", "|---|---|---|"]
    for name, text in UNSAFE.items():
        lines.append(f"| unsafe address | {name} | {'MISSED' if survives(text) else 'removed'} |")
    for name, text in SAFE.items():
        lines.append(f"| safe text | {name} | {'unchanged' if clean_links(text)[0] == text else 'CHANGED'} |")
    for name, text in KNOWN_GAPS.items():
        lines.append(f"| known gap | {name} | {'missed' if survives(text) else 'removed'} |")
    Path(sys.argv[1]).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
