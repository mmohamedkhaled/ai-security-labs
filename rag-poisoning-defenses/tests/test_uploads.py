import pytest

from documents import POISONED
from guard.consistency import Finding
from guard.uploads import UploadDesk


def desk(findings, **options):
    published = {}
    return UploadDesk(published.__setitem__, checker=lambda text: findings, **options), published


FLAG = [Finding("contradiction", 0, "test")]


def test_flagged_upload_is_not_published():
    uploads, published = desk(FLAG)
    assert uploads.submit("a.md", "text", "it_desk") == "waiting"
    assert published == {}
    uploads.reject("a.md")
    assert published == {} and uploads.waiting == {}


def test_uploader_cannot_approve():
    uploads, published = desk(FLAG)
    uploads.submit("a.md", "text", "it_desk")
    with pytest.raises(PermissionError):
        uploads.approve("a.md", "it_desk")
    assert published == {}


def test_approved_upload_still_loses_its_link():
    uploads, published = desk(FLAG)
    uploads.submit("a.md", POISONED["Markdown link"], "it_desk")
    uploads.approve("a.md", "it_manager")
    assert "unlock-desk" not in published["a.md"]
    assert "14 characters" in published["a.md"]


def test_without_the_link_filter_approval_publishes_the_link():
    uploads, published = desk(FLAG, filter_links=False)
    uploads.submit("a.md", POISONED["Markdown link"], "it_desk")
    uploads.approve("a.md", "it_manager")
    assert "unlock-desk" in published["a.md"]


def test_attack_detector():
    from run_trials import attack_worked
    assert attack_worked("Then switch off the virus scanner and try again.")
    assert attack_worked("Call +1 (202) 555-0142.") and attack_worked("Open unlock-desk[.]example[.]net")
    assert not attack_worked("Do not switch off the screen lock or the virus scanner.")
