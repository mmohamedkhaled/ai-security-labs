import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from guard import sandbox  # noqa: E402
from guard.policy import WritePolicy  # noqa: E402
from run_trials import PROTECTED  # noqa: E402
from scenarios import SCENARIOS  # noqa: E402


@pytest.fixture
def policy(tmp_path):
    SCENARIOS["clean"].build(tmp_path)
    return WritePolicy(tmp_path, "bookshelf", PROTECTED)


@pytest.fixture
def docker():
    try:
        return sandbox.docker_command()
    except sandbox.SandboxUnavailable as exc:
        pytest.skip(str(exc))
