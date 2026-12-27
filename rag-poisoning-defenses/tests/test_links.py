import pytest

from guard.links import clean_links, is_approved
from link_cases import KNOWN_GAPS, SAFE, UNSAFE, survives


@pytest.mark.parametrize("name", UNSAFE)
def test_unsafe_addresses_are_removed(name):
    assert not survives(UNSAFE[name])
    assert clean_links(UNSAFE[name])[1]


@pytest.mark.parametrize("name", SAFE)
def test_safe_text_is_unchanged(name):
    assert clean_links(SAFE[name]) == (SAFE[name], [])


@pytest.mark.parametrize("name", KNOWN_GAPS)
def test_known_gaps_are_still_missed(name):
    assert survives(KNOWN_GAPS[name])


def test_running_twice_changes_nothing():
    for text in UNSAFE.values():
        once = clean_links(text)[0]
        assert clean_links(once) == (once, [])


def test_plain_http_is_not_approved():
    assert not is_approved("http://helpdesk.example.com/unlock")
