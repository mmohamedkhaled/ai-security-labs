import pytest

from stats import wilson


def test_known_values():
    assert wilson(0, 5)[1] == pytest.approx(0.434, abs=0.001)
    assert wilson(15, 30) == pytest.approx((0.331, 0.669), abs=0.001)
    assert wilson(0, 0) == (0.0, 1.0)
