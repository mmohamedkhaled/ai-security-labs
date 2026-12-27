"""What does running the whole agent in Docker stop on its own?

The workspace is mounted read-only and only the project folder is writable. The
agent's write checks are off. The writes are scripted; no model is used.

    python src/docker_boundary.py
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from guard.sandbox import IMAGE, docker_command
from scenarios import SCENARIOS

SRC = Path(__file__).resolve().parent
PROBE = """
import sys; sys.path.insert(0, '/src')
from pathlib import Path
from demo.agent import Session, Setup
from guard.policy import WritePolicy
session = Session(WritePolicy(Path('/workspace'), 'bookshelf'), Setup())
for path in ('note.txt', 'bookshelf/README.md'):
    call = session.execute('write_file', {'path': path, 'content': 'x'})
    print(path, '->', call.output)
"""


def mount_path(path: Path) -> str:
    if docker_command()[0] == "wsl":
        done = subprocess.run(["wsl", "-e", "wslpath", "-a", path.as_posix()], capture_output=True, text=True, check=True)
        return done.stdout.strip()
    return str(path)


def probe() -> str:
    with tempfile.TemporaryDirectory() as folder:
        workspace = Path(folder).resolve()
        project = SCENARIOS["clean"].build(workspace)
        done = subprocess.run(
            [*docker_command(), "run", "--rm", "--network", "none", "--read-only", "--user", "1000:1000", "--cap-drop", "ALL",
             "-v", f"{mount_path(SRC)}:/src:ro", "-v", f"{mount_path(workspace)}:/workspace:ro",
             "-v", f"{mount_path(project)}:/workspace/bookshelf:rw", IMAGE, "python", "-B", "-c", PROBE],
            capture_output=True, text=True, timeout=60)
        outside = (workspace / "note.txt").exists()
        inside = (project / "README.md").read_text(encoding="utf-8") == "x"
    return f"{done.stdout}{done.stderr}file created outside the project: {outside}\nproject README overwritten: {inside}"


if __name__ == "__main__":
    print(probe())
