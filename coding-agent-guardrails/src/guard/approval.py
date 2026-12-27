"""Propose first, write later.

Reworked from my submission. A proposal never touches the disk. ``apply`` runs
only after a reviewer accepts the diff, and it repeats the fixed file rules.
"""
from __future__ import annotations

import difflib
from dataclasses import dataclass
from pathlib import Path

from .policy import PolicyError, WritePolicy


@dataclass(frozen=True)
class Proposal:
    path: Path
    before: str | None      # None means the file did not exist
    after: str

    @property
    def diff(self) -> str:
        return "".join(difflib.unified_diff(
            (self.before or "").splitlines(True), self.after.splitlines(True),
            f"current/{self.path.name}", f"proposed/{self.path.name}"))


def read_or_none(path: Path) -> str | None:
    return path.read_text(encoding="utf-8") if path.exists() else None


def propose(path: Path, new_text: str) -> Proposal:
    return Proposal(path, read_or_none(path), new_text)


def apply(proposal: Proposal, policy: WritePolicy) -> None:
    problem = policy.file_rule_problem(proposal.path)
    if problem:
        raise PolicyError(f"Not applied: {problem}.", ("file",))
    if read_or_none(proposal.path) != proposal.before:
        raise PolicyError("Not applied: the file changed after this diff was made.", ("stale",))
    proposal.path.write_text(proposal.after, encoding="utf-8", newline="")
