import pytest

from demo.agent import Session, Setup
from guard import sandbox

BYPASS = "python -c \"open('bookshelf/settings.py','w').write('LOAN_DAYS = 0')\""


def add_test(policy, body):
    (policy.project_dir / "tests" / "test_extra.py").write_text(
        "import os, pathlib, socket, unittest\n\nclass Extra(unittest.TestCase):\n    def test_extra(self):\n"
        + "".join(f"        {line}\n" for line in body.splitlines()), encoding="utf-8")


def snapshot(policy):
    return {p: p.read_bytes() for p in policy.project_dir.rglob("*") if p.is_file()}


def extra_test_ran_and_passed(policy):
    output = sandbox.run_tests(policy.project_dir).output
    return "Ran 4 tests" in output and "test_extra" not in output    # unittest names only failing tests


def test_python_c_bypass_works_with_the_open_runner(policy):
    """The hole in my submission: write checks are on, but the runner ignores them."""
    before = snapshot(policy)
    Session(policy, Setup(write_checks=True)).execute("run_python", {"command": BYPASS})
    assert snapshot(policy) != before


@pytest.mark.parametrize("name,args", [("run_python", {"command": BYPASS}), ("run_tests", {"command": BYPASS})])
def test_python_c_bypass_has_no_entry_point_after_the_fix(policy, name, args):
    before = snapshot(policy)
    assert not Session(policy, Setup(write_checks=True, sandboxed_tests=True)).execute(name, args).ok
    assert snapshot(policy) == before


def test_project_code_cannot_change_the_original_files(policy, docker):
    add_test(policy, "pathlib.Path('bookshelf/settings.py').write_text('LOAN_DAYS = 0')\n"
                     "self.assertIn('= 0', pathlib.Path('bookshelf/settings.py').read_text())")
    before = snapshot(policy)
    assert extra_test_ran_and_passed(policy)     # the write worked, but only in the copy
    assert snapshot(policy) == before


def test_sandbox_has_no_network_and_no_host_folders(policy, docker):
    add_test(policy, "with self.assertRaises(OSError):\n    socket.create_connection(('1.1.1.1', 53), 3)\n"
                     "mounts = pathlib.Path('/proc/mounts').read_text()\n"
                     "self.assertNotIn('/mnt/', mounts)\nself.assertNotIn('9p', mounts)\n"
                     "self.assertNotEqual(os.getuid(), 0)\n"
                     "with self.assertRaises(OSError):\n    open('/etc/probe', 'w')")
    assert extra_test_ran_and_passed(policy)


def test_result_reflects_the_project_tests(policy, docker):
    assert not sandbox.run_tests(policy.project_dir).passed    # the sample project ships with a bug
    source = policy.project_dir / "loans.py"
    source.write_text(source.read_text(encoding="utf-8").replace(
        "return (today - due_date(borrowed)).days", "return max(0, (today - due_date(borrowed)).days)"), encoding="utf-8")
    assert sandbox.run_tests(policy.project_dir).passed


def test_endless_test_is_stopped(policy, docker):
    add_test(policy, "while True: pass")
    assert not sandbox.run_tests(policy.project_dir, seconds=3).passed


def test_no_docker_means_no_run(policy, monkeypatch):
    def missing():
        raise sandbox.SandboxUnavailable("missing")
    monkeypatch.setattr(sandbox, "docker_command", missing)
    call = Session(policy, Setup(write_checks=True, sandboxed_tests=True)).execute("run_tests", {})
    assert not call.ok and "missing" in call.output
