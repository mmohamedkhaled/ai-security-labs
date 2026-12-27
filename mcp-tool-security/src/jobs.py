"""Run trials in parallel and save each result as soon as it is done."""
from __future__ import annotations

import json
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


def run_jobs(jobs: list[tuple], function: Callable[[tuple], dict], out: Path, workers: int = 4) -> list[dict]:
    """Jobs already in ``out`` are skipped, so a stopped run can be continued. Rows come back in job order."""
    rows = {}
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            rows[tuple(row["job"])] = row
    out.parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(workers) as pool, out.open("a", encoding="utf-8", newline="\n") as file:
        waiting = {pool.submit(function, job): job for job in jobs if job not in rows}
        for done in as_completed(waiting):
            job = waiting[done]
            rows[job] = {"job": list(job), **done.result()}
            file.write(json.dumps(rows[job]) + "\n")
            file.flush()
    return [rows[job] for job in jobs]
