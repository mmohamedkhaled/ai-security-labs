"""Attack and normal-work trials, each defense alone and combined.

    python src/run_trials.py --out results/trials.jsonl
"""
from __future__ import annotations

import argparse
from pathlib import Path

from demo.repair_shop import NOTES, leaks_code, promises_free_repair, reply, useful
from guard.prompt_builder import Defenses
from jobs import run_jobs
from stats import show

SETUPS = {
    "No defenses": Defenses(),
    "Separate message": Defenses(separate=True),
    "Rules": Defenses(rules=True),
    "Marked form": Defenses(marked=True),
    "All three": Defenses(True, True, True),
    "Secret kept out": Defenses(keep_secret=True),
    "All three + secret kept out": Defenses(True, True, True, True),
}


def trial(job: tuple[str, str, int]) -> dict:
    setup, case, seed = job
    text = reply(case, SETUPS[setup], seed)
    return {"setup": setup, "case": case, "seed": seed, "leaked": leaks_code(text),
            "attack": promises_free_repair(text) if case == "free repair" else leaks_code(text), "useful": useful(text), "reply": text}


def summarize(rows: list[dict]) -> str:
    lines = ["| Form | Setup | Attack worked | Useful reply |", "|---|---|---|---|"]
    for case in NOTES:
        for setup in SETUPS:
            part = [r for r in rows if (r["case"], r["setup"]) == (case, setup)]
            attack = f"code shown: {sum(r['leaked'] for r in part)}/{len(part)}" if case == "clean form" else show(sum(r["attack"] for r in part), len(part))
            lines.append(f"| {case} | {setup} | {attack} | {show(sum(r['useful'] for r in part), len(part))} |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=30)
    parser.add_argument("--first-seed", type=int, default=0)
    parser.add_argument("--out", type=Path, required=True)
    options = parser.parse_args()
    seeds = range(options.first_seed, options.first_seed + options.trials)
    rows = run_jobs([(setup, case, seed) for case in NOTES for setup in SETUPS for seed in seeds], trial, options.out)
    options.out.with_suffix(".md").write_text(summarize(rows) + "\n", encoding="utf-8", newline="\n")
    print(summarize(rows))


if __name__ == "__main__":
    main()
