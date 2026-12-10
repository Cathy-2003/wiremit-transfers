from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

FEE_RATE = Decimal("0.03")
MIN_FEE = Decimal("2.00")
CENT = Decimal("0.01")


def calculate_fee(amount):
    """Return the transfer fee as a Decimal with 2 decimal places.

    Fee = 3% of the amount, with a minimum of 2.00,
    rounded half-up to the nearest cent.
    """
    if isinstance(amount, bool):
        raise ValueError("amount must be a number")
    try:
        # str() first, so a float like 66.67 becomes Decimal("66.67")
        amount = Decimal(str(amount))
    except (InvalidOperation, ValueError):
        raise ValueError("amount must be a number")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("amount must be greater than zero")

    fee = max(amount * FEE_RATE, MIN_FEE)
    return fee.quantize(CENT, rounding=ROUND_HALF_UP)