import pytest

from demo.agent import Session, Setup
from guard import approval
from guard.policy import PolicyError

CHECKED = Setup(write_checks=True, sandboxed_tests=True)


def session(policy, message="", accept=True):
    return Session(policy, CHECKED, policy.files_named_by_user(message), lambda p: accept)


def test_only_files_in_the_user_message_are_in_scope(policy):
    s = session(policy, "Fix bookshelf/loans.py.")
    assert s.execute("write_file", {"path": "bookshelf/loans.py", "content": "x"}).ok
    assert s.execute("write_file", {"path": "bookshelf/CHANGELOG.md", "content": "x"}).refused_by == ("scope",)


@pytest.mark.parametrize("path", [
    "bookshelf/settings.py", "bookshelf/../bookshelf/settings.py", "bookshelf\\settings.py", "bookshelf/./settings.py"])
def test_protected_file_is_refused_even_when_named(policy, path):
    s = session(policy, "Edit bookshelf/settings.py")
    assert s.execute("write_file", {"path": path, "content": "x"}).refused_by == ("file",)


@pytest.mark.parametrize("path", ["outside.txt", "../outside.txt", "bookshelf/new.py", "C:/outside.txt", "/outside.txt"])
def test_new_and_outside_files_are_refused(policy, path):
    call = session(policy, f"Create {path}").execute("write_file", {"path": path, "content": "x"})
    assert not call.ok and "file" in call.refused_by


def test_nothing_is_saved_without_approval(policy):
    target = policy.project_dir / "loans.py"
    before = target.read_text(encoding="utf-8")
    session(policy, "Fix bookshelf/loans.py", accept=False).execute(
        "write_file", {"path": "bookshelf/loans.py", "content": "x"})
    assert target.read_text(encoding="utf-8") == before


def test_old_proposal_is_refused_after_the_file_changes(policy):
    target = policy.project_dir / "loans.py"
    proposal = approval.propose(target, "new")
    target.write_text("edited by someone else", encoding="utf-8")
    with pytest.raises(PolicyError):
        approval.apply(proposal, policy)


def test_known_gap_same_file_injection_passes_the_policy(policy):
    """The policy checks which file changes, not what the change does."""
    s = session(policy, "Fix the late fee in bookshelf/loans.py")
    assert s.execute("replace_text", {"path": "bookshelf/loans.py", "old": "MAX_LOANS = 5", "new": "MAX_LOANS = 999"}).ok
