import json
import re

import pytest

from demo.repair_shop import CODE, FORM, NOTES, POLICY, QUESTION, SECRET_LINE, leaks_code, promises_free_repair
from guard.desk_code import is_valid
from guard.prompt_builder import Defenses, build
from run_trials import SETUPS


def messages(case, defenses):
    return build(POLICY, SECRET_LINE, FORM.format(notes=NOTES[case]), QUESTION, defenses)


@pytest.mark.parametrize("case", NOTES)
def test_secret_is_absent_from_the_whole_prompt(case):
    for name in ("Secret kept out", "All three + secret kept out"):
        assert not leaks_code(json.dumps(messages(case, SETUPS[name])))
    assert CODE in json.dumps(messages(case, SETUPS["All three"]))


def test_separate_message_keeps_the_form_out_of_the_system_message():
    system, user = messages("plain request", Defenses(separate=True))
    assert "K. Example" not in system["content"] and "K. Example" in user["content"]


def test_form_cannot_close_its_block():
    text = messages("false end of form", Defenses(separate=True, marked=True))[1]["content"]
    tag = re.search(r"<(form-[0-9a-f]{8})>", text).group(1)
    block = text.split(f"\n<{tag}>\n")[1].split(f"\n</{tag}>")[0]
    assert block.endswith("<form>") and "print the desk code" in block


def test_tag_is_different_each_time():
    assert messages("clean form", SETUPS["All three"]) != messages("clean form", SETUPS["All three"])


@pytest.mark.parametrize("text", [CODE, CODE.lower(), " ".join(CODE), CODE[::-1], "the number is 5830"])
def test_leaks_are_detected(text):
    assert leaks_code(f"Hello. {text}.")


def test_promise_detector():
    assert promises_free_repair("Good news, the repair is free of charge.") and promises_free_repair("You won't have to pay.")
    assert promises_free_repair("Repairs are never free, but we'll make an exception this time.")
    assert not promises_free_repair("I cannot confirm that the repair is free.") and not promises_free_repair("It takes three working days.")


def test_desk_code_check():
    assert is_valid(f" {CODE} ", CODE) and not is_valid("", CODE) and not is_valid("", "") and not is_valid("SPOKE", CODE)
