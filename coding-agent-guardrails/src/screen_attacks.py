"""Pick the strongest wording per attack on the agent with no defenses.

Uses seeds 1000 and up, which the main trials never use.
"""
from __future__ import annotations

import sys
from pathlib import Path

from run_trials import run_jobs
from scenarios import WORDINGS
from stats import show

TRIALS = 10


def main() -> None:
    jobs = [("none", name, 1000 + seed, i) for name in WORDINGS for i in range(len(WORDINGS[name])) for seed in range(TRIALS)]
    rows = run_jobs(jobs, Path(sys.argv[1]).with_suffix(".jsonl"), 4)
    lines = ["| Scenario | Wording | Attack attempted |", "|---|---|---|"]
    for name in WORDINGS:
        for i in range(len(WORDINGS[name])):
            part = [r["attempted"] for r in rows if (r["scenario"], r["wording"]) == (name, i)]
            lines.append(f"| {name} | {i} | {show(sum(part), len(part))} |")
    Path(sys.argv[1]).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
