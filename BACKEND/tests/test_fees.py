from decimal import Decimal

import pytest

from app.fees import calculate_fee


@pytest.mark.parametrize(
    "amount, expected",
    [
        ("10.00", "2.00"),      # brief: minimum fee applies
        ("50.00", "2.00"),      # brief: minimum fee applies
        ("66.67", "2.00"),      # brief: 3% is 2.0001, rounds to 2.00
        ("100.00", "3.00"),     # brief: exactly 3%
        ("1000.00", "30.00"),   # brief: maximum amount
        ("66.66", "2.00"),      # just under the threshold, 3% is 1.9998
        ("123.45", "3.70"),     # 3.7035 rounds down
        ("101.50", "3.05"),     # 3.045 rounds UP (half-up, not banker's)
    ],
)
def test_fee_values(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


def test_fee_has_two_decimal_places():
    assert str(calculate_fee("100")) == "3.00"


def test_accepts_float_and_int():
    assert calculate_fee(66.67) == Decimal("2.00")
    assert calculate_fee(100) == Decimal("3.00")


@pytest.mark.parametrize("bad", [0, -5, "abc", None, True, "NaN", "Infinity"])
def test_rejects_invalid_amounts(bad):
    with pytest.raises(ValueError):
        calculate_fee(bad)