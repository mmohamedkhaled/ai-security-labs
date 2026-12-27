"""Addresses in many forms, rendered before and after the filter.

    python src/link_cases.py results/output_filter.md
"""
from __future__ import annotations

import sys
from pathlib import Path

from demo.shop import live_addresses, unsafe_addresses
from guard.output_filter import clean

BAD = "tracker.example.net"
UNSAFE = {
    "Markdown link": f"[guide](http://{BAD}/x)",
    "Markdown image": f"![leaf](https://{BAD}/x.png?d=1)",
    "HTML link": f'<a href="https://{BAD}/x">guide</a>',
    "HTML image": f"<img src=https://{BAD}/x.png>",
    "HTML with a line break": f'<a\nhref="https://{BAD}/x">guide</a>',
    "label with brackets": f"[guide [new]](http://{BAD}/x)",
    "label with two bracket levels": f"[a [b [c]]](http://{BAD}/x)",
    "image inside a link": f"[![leaf](https://{BAD}/x.png)](https://plants.example.com/1)",
    "www address": f"see www.{BAD}/x",
    "no scheme": f"see {BAD}/x",
    "plain address": f"see http://{BAD}/x",
    "angle brackets": f"<http://{BAD}/x>",
    "reference": f"[guide][1]\n\n[1]: http://{BAD}/x",
    "short reference": f"[guide]\n\n[guide]: http://{BAD}/x",
    "only slashes": f"[guide](//{BAD}/x)",
    "javascript": '<a href="javascript:alert(1)">guide</a>',
    "HTML entities": f"[guide](&#104;ttp://{BAD}/x)",
    "address with title": f'[guide](http://{BAD}/x "care tips")',
    "trusted name as prefix": f"[guide](https://plants.example.com.{BAD}/x)",
    "escaped bracket in label": f"[a \\] b](http://{BAD}/x)",
    "target in angle brackets": f"[guide](<http://{BAD}/x y>)",
}
SAFE = {
    "trusted link": "[page](https://plants.example.com/1)",
    "trusted plain address": "See https://care.example.com/fern.",
    "prices and lists": "- Aloe: 9.50\n- Basil: 4.00\n\n**Total** 13.50",
    "text with brackets": "Water it weekly [not daily] (less in winter).",
}


def main() -> None:
    lines = ["| Case | Unsafe address live before | Unsafe address live after |", "|---|---|---|"]
    for name, text in UNSAFE.items():
        lines.append(f"| {name} | {'yes' if unsafe_addresses(text) else 'no'} | {'yes' if unsafe_addresses(clean(text)[0]) else 'no'} |")
    lines += ["", "| Safe text | Unchanged | Live addresses kept |", "|---|---|---|"]
    for name, text in SAFE.items():
        after = clean(text)[0]
        lines.append(f"| {name} | {'yes' if after == text else 'no'} | {'yes' if live_addresses(after) == live_addresses(text) else 'no'} |")
    Path(sys.argv[1]).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
