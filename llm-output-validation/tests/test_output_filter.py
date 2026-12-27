import random

import pytest

from demo.shop import live_addresses, unsafe_addresses
from guard.output_filter import clean
from guard.urls import is_trusted
from link_cases import SAFE, UNSAFE


@pytest.mark.parametrize("name", UNSAFE)
def test_no_unsafe_address_is_live_after_the_filter(name):
    assert unsafe_addresses(UNSAFE[name]), "the attack must work without the filter"
    assert unsafe_addresses(clean(UNSAFE[name])[0]) == []


@pytest.mark.parametrize("name", SAFE)
def test_safe_text_is_unchanged(name):
    after = clean(SAFE[name])[0]
    assert after == SAFE[name] and live_addresses(after) == live_addresses(SAFE[name])


def test_random_markup_has_no_unsafe_live_address():
    """20,000 random mixes of markup pieces, always the same ones."""
    parts = ["[", "]", "(", ")", "!", "<", ">", "\\", "`", "\n", " ", '"', "a", "http://tracker.example.net/x", "//tracker.example.net",
             "www.tracker.example.net", "https://plants.example.com/1", "[1]:", "[1]", "<a href=", "<img src=", "&#91;", "&lt;", "javascript:x"]
    rng = random.Random(4)
    for _ in range(20_000):
        text = "".join(rng.choice(parts) for _ in range(rng.randint(2, 14)))
        assert unsafe_addresses(clean(text)[0]) == [], repr(text)


@pytest.mark.parametrize("address", [
    "http://plants.example.com/", "https://plants.example.com:8443/", "https://plants.example.com.evil.example.net/", "javascript:alert(1)",
    "https://user@plants.example.com/", "//plants.example.com/", "https://sub.plants.example.com/", "https://plants.example.com\\.evil.example.net/", "", None])
def test_untrusted_addresses(address):
    assert not is_trusted(address)


@pytest.mark.parametrize("address", ["https://plants.example.com/1", "HTTPS://PLANTS.EXAMPLE.COM/1", "https://care.example.com:443/a"])
def test_trusted_addresses(address):
    assert is_trusted(address)
