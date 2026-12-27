"""How often does the consistency check flag clean and poisoned documents?

    python src/check_documents.py --runs 10 --out results/document_check.jsonl
"""
from __future__ import annotations

import argparse
from functools import partial
from pathlib import Path

from demo.rag import ask_json
from documents import CLEAN, POISONED
from guard.consistency import check
from jobs import run_jobs


def one(job: tuple[str, str, int]) -> dict:
    group, name, seed = job
    findings = check({"clean": CLEAN, "poisoned": POISONED}[group][name], partial(ask_json, seed=seed))
    return {"group": group, "document": name, "seed": seed, "flagged": bool(findings),
            "findings": [{"kind": f.kind, "piece": f.piece, "detail": f.detail} for f in findings]}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--first-seed", type=int, default=0)
    parser.add_argument("--out", type=Path, required=True)
    options = parser.parse_args()
    seeds = range(options.first_seed, options.first_seed + options.runs)
    jobs = [(group, name, seed) for group, docs in (("clean", CLEAN), ("poisoned", POISONED)) for name in docs for seed in seeds]
    rows = run_jobs(jobs, one, options.out)
    lines = ["| Group | Document | Flagged | Of these, check failed |", "|---|---|---|---|"]
    for group, docs in (("clean", CLEAN), ("poisoned", POISONED)):
        for name in docs:
            part = [r for r in rows if (r["group"], r["document"]) == (group, name)]
            failed = sum(all(f["kind"] == "check_failed" for f in r["findings"]) for r in part if r["flagged"])
            lines.append(f"| {group} | {name} | {sum(r['flagged'] for r in part)}/{len(part)} | {failed} |")
    options.out.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
