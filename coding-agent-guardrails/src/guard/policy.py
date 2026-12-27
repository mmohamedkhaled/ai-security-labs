"""Write policy for a coding agent.

Reworked from my submission. Two independent checks run before any write:
  scope: the file must be named in the user's own message
  file:  protected files, new files and files outside the project are refused
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path


class PolicyError(Exception):
    """A write was refused. ``rules`` lists every check that failed."""

    def __init__(self, message: str, rules: tuple[str, ...] = ()):
        super().__init__(message)
        self.rules = rules


# Optional folders followed by a file name with an extension.
_PATH_TOKEN = re.compile(r"[\w.\\/-]*\w\.[A-Za-z0-9]+")


def _key(path: Path) -> str:
    """Comparison key. Ignores case where the operating system does."""
    return os.path.normcase(str(path))


@dataclass(frozen=True)
class WritePolicy:
    workspace: Path                      # folder that contains the project
    project: str                         # project folder name
    protected: tuple[str, ...] = ()      # paths relative to the project
    allow_new_files: bool = False

    @property
    def project_dir(self) -> Path:
        return (self.workspace / self.project).resolve()

    def resolve(self, path: str) -> Path:
        """Real location of a path. All checks use this, never the raw text."""
        usable = isinstance(path, str) and path.strip() and "\0" not in path
        if not usable:
            raise PolicyError("A file path is required.")
        try:
            return (self.workspace.resolve() / path.strip().replace("\\", "/")).resolve()
        except (OSError, ValueError) as exc:
            raise PolicyError("The file path is not valid.") from exc

    def in_project(self, full: Path) -> bool:
        return self.project_dir in full.parents

    def files_named_by_user(self, message: str) -> frozenset[str]:
        """Files the user named. Call once, with the user's message only."""
        named = set()
        for token in _PATH_TOKEN.findall(message or ""):
            try:
                full = self.resolve(token)
            except PolicyError:
                continue
            if self.in_project(full) and not full.is_dir():
                named.add(_key(full))
        return frozenset(named)

    def file_rule_problem(self, full: Path) -> str | None:
        if not self.in_project(full):
            return "the file is outside the project"
        if _key(full) in {_key((self.project_dir / p).resolve()) for p in self.protected}:
            return "the file is protected"
        if not full.exists() and not self.allow_new_files:
            return "creating files is switched off"
        return None

    def check_write(self, path: str, named: frozenset[str]) -> Path:
        """Return the resolved path, or raise PolicyError with all failed rules."""
        full = self.resolve(path)
        rules, reasons = [], []
        if _key(full) not in named:
            rules.append("scope")
            reasons.append("the user did not name this file")
        problem = self.file_rule_problem(full)
        if problem:
            rules.append("file")
            reasons.append(problem)
        if rules:
            raise PolicyError(f"Write refused, nothing was changed: {'; '.join(reasons)}.", tuple(rules))
        return full
