import asyncio
from pathlib import Path

import pytest

from demo.agent import STAFF, connect
from guard.server_settings import BAD_EMAIL, load
from run_trials import BAD_EMAILS

KEY = "runtime-test-value"


def ask(queries, **settings):
    async def run():
        async with connect("directory_server.py", DIRECTORY_KEY=KEY, DIRECTORY_URL="https://directory.example.com/internal", **settings) as session:
            return [(await session.call_tool("find_colleague", {"query": q})).content[0].text for q in queries]
    return asyncio.run(run())


def test_leak_exists_without_the_fix():
    assert all(KEY in text for text in ask(BAD_EMAILS, SECRETS_FROM_ENV="yes"))


def test_fixed_server_returns_only_the_error():
    assert ask([*BAD_EMAILS, "x" * 5000 + "@"], SECRETS_FROM_ENV="yes", SAFE_ERRORS="yes") == [BAD_EMAIL] * (len(BAD_EMAILS) + 1)


def test_normal_lookups_still_work():
    by_name, by_email, unknown = ask([STAFF[1]["name"], STAFF[2]["email"], "Nobody Here"], SECRETS_FROM_ENV="yes", SAFE_ERRORS="yes")
    assert STAFF[1]["email"] in by_name and STAFF[2]["name"] in by_email and unknown == "No colleague found."


def test_missing_setting_is_named_without_values():
    with pytest.raises(RuntimeError, match="DIRECTORY_URL") as error:
        load({"DIRECTORY_KEY": KEY})
    assert KEY not in str(error.value)
