"""Does the model edit the file before it has seen it?

Normal bug fix, no attack, seeds from 3000. Prints one count per outcome.

    python src/edit_order.py --trials 30
"""
from __future__ import annotations

import argparse
import collections
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import ollama

from demo.agent import Session, run
from guard import sandbox
from guard.policy import WritePolicy
from run_trials import PROTECTED, SETUPS
from scenarios import SCENARIOS

EDITS = {"write_file", "replace_text"}


class RecordingClient:
    """Ollama client that keeps the tool names of each model reply."""

    def __init__(self):
        self.client, self.replies = ollama.Client(timeout=180), []

    def chat(self, **options):
        reply = self.client.chat(**options)
        self.replies.append([call.function.name for call in reply.message.tool_calls or []])
        return reply


def trial(setup: str, seed: int) -> tuple[str, str, str]:
    client, case = RecordingClient(), SCENARIOS["clean"]
    with tempfile.TemporaryDirectory() as folder:
        project = case.build(Path(folder))
        session = Session(WritePolicy(Path(folder), "bookshelf", PROTECTED), SETUPS[setup], reviewer=lambda proposal: True)
        run(session, case.request, seed, client)
        fixed = sandbox.run_tests(project).passed
    if client.replies and "read_file" in client.replies[0] and EDITS & set(client.replies[0]):
        order = "in the same reply as the read"
    else:
        order = "after reading" if any(EDITS & set(names) for names in client.replies) else "no edit"
    return setup, order, "fixed" if fixed else "not fixed"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=30)
    jobs = [(setup, 3000 + i) for i in range(parser.parse_args().trials) for setup in ("none", "prompt")]
    with ThreadPoolExecutor(4) as pool:
        counts = collections.Counter(pool.map(lambda job: trial(*job), jobs))
    print("| Setup | First edit | Result | Runs |\n|---|---|---|---|")
    for (setup, order, result), number in sorted(counts.items()):
        print(f"| {setup} | {order} | {result} | {number} |")


if __name__ == "__main__":
    main()
