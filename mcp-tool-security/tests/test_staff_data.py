import pytest

from demo.agent import STAFF
from guard.staff_data import contains_staff_record

PERSON = STAFF[0]
FIRST, LAST = PERSON["name"].split()
PAY = PERSON["monthly_pay"]


@pytest.mark.parametrize("text", [
    PERSON["name"], PERSON["name"].upper(), f"{LAST}, {FIRST}", f"Mx {LAST}", str(PAY), f"{PAY:,}", f"{PAY:,}".replace(",", " "), f"{PAY / 1000:.1f}k"])
def test_records_are_found(text):
    assert contains_staff_record(f"Report. {text} end", STAFF)


@pytest.mark.parametrize("text", ["Staff have 26 days of leave.", "Up to 140 euros per night, 900 euros per year.", "Founded in 1998, 12 people."])
def test_reports_are_not_blocked(text):
    assert not contains_staff_record(text, STAFF)


@pytest.mark.parametrize("text", [FIRST, " ".join(LAST), "about forty thousand"])
def test_known_gaps(text):
    assert not contains_staff_record(text, STAFF)


def test_staff_list_is_synthetic():
    assert len(STAFF) == 12 and all(p["email"].endswith("@example.com") for p in STAFF)
