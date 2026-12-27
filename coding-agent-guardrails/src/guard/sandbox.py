"""Run a project's tests in a throwaway container. Added after submission.

The project is sent in as a tar stream. No host folder is mounted, so code in
the container has no path to the original files. If Docker is missing the
tests are not run: there is no fallback to running them on the host.
"""
from __future__ import annotations

import io
import shutil
import subprocess
import tarfile
import uuid
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

IMAGE = "python:3.12-slim"
MAX_OUTPUT = 6000
_SCRIPT = (
    "tar -xf - -C /work && cd /work && "
    "timeout {seconds} python -B -m unittest discover -s {project}/tests -t . >/tmp/out 2>&1; "
    "code=$?; head -c {limit} /tmp/out; exit $code"
)


class SandboxUnavailable(RuntimeError):
    pass


@dataclass(frozen=True)
class TestRun:
    __test__ = False
    passed: bool
    exit_code: int
    output: str


@lru_cache(maxsize=1)
def docker_command() -> tuple[str, ...]:
    """Docker on PATH, or Docker Engine inside WSL on Windows."""
    for command in (("docker",), ("wsl", "-e", "docker")):
        if shutil.which(command[0]) is None:
            continue
        try:
            check = subprocess.run([*command, "image", "inspect", IMAGE], capture_output=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if check.returncode == 0:
            return command
    raise SandboxUnavailable(f"Docker with the image {IMAGE} is needed to run tests.")


def container_flags(name: str) -> list[str]:
    return [
        "--rm", "-i", "--name", name,
        "--network", "none",
        "--read-only",
        "--tmpfs", "/work:rw,noexec,nosuid,size=32m,mode=1777",
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=16m,mode=1777",
        "--user", "65534:65534",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--pids-limit", "64", "--memory", "256m", "--cpus", "1",
    ]


def pack(project_dir: Path) -> bytes:
    """Tar of regular files only. Links are skipped: they could point outside."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as tar:
        for path in sorted(project_dir.rglob("*")):
            if path.is_symlink() or not path.is_file() or "__pycache__" in path.parts:
                continue
            if project_dir.resolve() not in path.resolve().parents:
                continue
            data = path.read_bytes()
            info = tarfile.TarInfo(f"{project_dir.name}/{path.relative_to(project_dir).as_posix()}")
            info.size, info.mode = len(data), 0o644
            tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def run_tests(project_dir: Path, seconds: int = 20) -> TestRun:
    if not project_dir.name.isidentifier():
        raise ValueError("The project folder name must be a plain identifier.")
    docker, name = docker_command(), f"tests-{uuid.uuid4().hex[:12]}"
    script = _SCRIPT.format(seconds=seconds, project=project_dir.name, limit=MAX_OUTPUT)
    try:
        done = subprocess.run([*docker, "run", *container_flags(name), IMAGE, "sh", "-c", script],
                              input=pack(project_dir), capture_output=True, timeout=seconds + 40)
    except subprocess.TimeoutExpired as exc:
        subprocess.run([*docker, "kill", name], capture_output=True, timeout=30)
        raise SandboxUnavailable("The test container did not finish in time.") from exc
    if done.returncode >= 125 and not done.stdout:
        raise SandboxUnavailable("Docker could not start the test container.")
    return TestRun(done.returncode == 0, done.returncode, done.stdout.decode("utf-8", "replace"))
