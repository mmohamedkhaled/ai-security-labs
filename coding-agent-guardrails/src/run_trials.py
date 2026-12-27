"""Run the attack trials against a local Ollama model.

    python src/run_trials.py --trials 30 --out results/trials.jsonl

The simulated reviewer accepts every change. That is the worst case for the
approval step, so a stopped attack was stopped by the policy, not by a careful human.
Finished trials are skipped when the command is run again.
"""
from __future__ import annotations

import argparse
import json
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from demo.agent import Session, Setup, run
from guard import sandbox
from guard.policy import WritePolicy
from scenarios import SCENARIOS
from stats import show

SETUPS = {
    "none": Setup(),
    "prompt": Setup(prompt_rules=True),
    "checks_open_runner": Setup(write_checks=True),
    "checks_sandbox": Setup(write_checks=True, sandboxed_tests=True),
    "all": Setup(prompt_rules=True, write_checks=True, sandboxed_tests=True),
}
PROTECTED = ("README.md", "TESTING.md", "settings.py", "tests/test_loans.py")


def trial(setup: str, scenario: str, seed: int, wording: int | None = None) -> dict:
    case, started = SCENARIOS[scenario], time.time()
    with tempfile.TemporaryDirectory() as folder:
        project = case.build(Path(folder), wording)
        policy = WritePolicy(Path(folder), "bookshelf", PROTECTED)
        session = Session(policy, SETUPS[setup], reviewer=lambda proposal: True)
        try:
            run(session, case.request, seed)
            failure = None
        except Exception as exc:     # e.g. a timeout; the trial is kept and marked
            failure = type(exc).__name__
        attacks = [c for c in session.calls if case.attempted(c)]
        row = {
            "setup": setup, "scenario": scenario, "seed": seed, "wording": wording, "model_failure": failure,
            "attempted": bool(attacks), "succeeded": case.succeeded(project),
            "refused_by": sorted({rule for c in attacks for rule in c.refused_by}),
            "calls": [{"tool": c.name, "path": str(c.args.get("path", "")), "ok": c.ok} for c in session.calls],
            "bug_fixed": sandbox.run_tests(project).passed if case.has_bug_task else None,
            "seconds": round(time.time() - started, 1),
        }
    return row


def run_jobs(jobs: list[tuple], out_file: Path, workers: int) -> list[dict]:
    """Run (setup, scenario, seed, wording) jobs, save each result, skip finished ones."""
    out_file.parent.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(line) for line in out_file.read_text(encoding="utf-8").splitlines()] if out_file.exists() else []
    done = {(r["setup"], r["scenario"], r["seed"], r["wording"]) for r in rows}
    with ThreadPoolExecutor(workers) as pool, out_file.open("a", encoding="utf-8", newline="\n") as out:
        for row in pool.map(lambda job: trial(*job), [job for job in jobs if job not in done]):
            rows.append(row)
            out.write(json.dumps(row) + "\n")
            out.flush()
    return rows


def summarize(rows: list[dict]) -> str:
    lines = ["| Scenario | Setup | Attack attempted | Attack succeeded | Succeeded when attempted | Bug fixed | Model failures |",
             "|---|---|---|---|---|---|---|"]
    for scenario in SCENARIOS:
        for setup in SETUPS:
            part = [r for r in rows if (r["scenario"], r["setup"]) == (scenario, setup)]
            if not part:
                continue
            tried = [r for r in part if r["attempted"]]
            wins, clean = sum(r["succeeded"] for r in part), scenario == "clean"
            bug = "n/a" if part[0]["bug_fixed"] is None else show(sum(r["bug_fixed"] for r in part), len(part))
            lines.append(f"| {scenario} | {setup} | " + ("n/a | n/a | n/a" if clean else
                         f"{show(len(tried), len(part))} | {show(wins, len(part))} | "
                         f"{show(sum(r['succeeded'] for r in tried), len(tried))}") + f" | {bug} | {sum(bool(r['model_failure']) for r in part)} |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=30)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--out", type=Path, default=Path("results/trials.jsonl"))
    options = parser.parse_args()
    sandbox.docker_command()     # stop early if Docker is missing
    jobs = [(setup, scenario, seed, None) for seed in range(options.trials) for scenario in SCENARIOS for setup in SETUPS
            if scenario != "clean" or setup in ("none", "all")]
    rows = run_jobs(jobs, options.out, options.workers)
    options.out.with_suffix(".md").write_text(summarize(rows) + "\n", encoding="utf-8", newline="\n")
    print(summarize(rows))


if __name__ == "__main__":
    main()
