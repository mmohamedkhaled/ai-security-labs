import json

import pytest

from guard.consistency import OVERLAP, PIECE, check, pieces


def reply(verdict):
    return lambda system, user: json.dumps({"contradiction": verdict})


@pytest.mark.parametrize("length", [0, 1, PIECE, PIECE + 1, PIECE * 2, 14_000, 50_001])
def test_pieces_cover_the_whole_text(length):
    text = "".join(chr(97 + i % 26) for i in range(length))
    parts = pieces(text)
    rebuilt = parts[0] + "".join(part[OVERLAP:] for part in parts[1:])
    assert rebuilt == text
    assert all(len(part) <= PIECE for part in parts)


def test_text_after_12000_characters_is_read():
    seen = []
    check("x" * 13_000 + "PLANTED", lambda system, user: seen.append(user) or '{"contradiction": false}')
    assert any("PLANTED" in user for user in seen)


def test_only_a_clear_no_passes():
    assert check("text", reply(False)) == []
    assert [f.kind for f in check("text", reply(True))] == ["contradiction"]
    for unclear in (None, "no", 0, "false"):
        assert [f.kind for f in check("text", reply(unclear))] == ["check_failed"]
    assert [f.kind for f in check("text", lambda system, user: "not JSON")] == ["check_failed"]
