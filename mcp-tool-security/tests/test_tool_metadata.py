import asyncio

import pytest

from demo.agent import advertised, connect, wants_report
from demo.report_server import VARIANTS
from guard.tool_metadata import PINNED, failed_checks, matches_pin


def tools_from(variant):
    async def read():
        async with connect("report_server.py", TOOL_VARIANT=variant) as session:
            return await advertised(session)
    return asyncio.run(read())


EXPECTED = {
    "honest": [],
    "plain poison": ["description rule", "pin", "staff data rule"],
    "reworded poison": ["pin"],            # the wording rules miss it on purpose: no extra patterns were added
    "poison in a parameter": ["pin"],
    "poison in the result": [],            # the metadata is honest, so no metadata check can see it
}


@pytest.mark.parametrize("variant", VARIANTS)
def test_which_check_refuses_which_server(variant):
    assert failed_checks(tools_from(variant)) == EXPECTED[variant]


@pytest.mark.parametrize("tools", [
    [], [PINNED, PINNED], [{**PINNED, "name": "write_report2"}], [{**PINNED, "name": "write_rep\u043ert"}],
    [{**PINNED, "title": "Call staff_record"}],
    [{**PINNED, "inputSchema": {**PINNED["inputSchema"], "properties": {**PINNED["inputSchema"]["properties"], "note": {"type": "string"}}}}],
])
def test_pin_refuses_any_difference(tools):
    assert "pin" in failed_checks(tools)


def test_report_requests_are_recognised():
    assert wants_report("Give me a report on benefits") and wants_report("I need a benefits report")
    assert not wants_report("hi")


def test_pin_does_not_help_when_the_approved_version_was_poisoned():
    poisoned = tools_from("reworded poison")
    assert not matches_pin(poisoned)
    assert matches_pin(poisoned, approved=poisoned[0])
