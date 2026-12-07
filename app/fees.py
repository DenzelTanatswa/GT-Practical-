"""Money-safe fee calculation for USD transfers."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

FEE_RATE = Decimal("0.03")
MINIMUM_FEE = Decimal("2.00")
CENT = Decimal("0.01")


def calculate_fee(amount: Decimal) -> Decimal:
    """Return 3% of amount, rounded to cents, with a USD 2 minimum."""
    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, ValueError):
        raise ValueError("amount must be a valid number") from None

    if not amount.is_finite() or amount < 0:
        raise ValueError("amount must be a finite, non-negative number")

    percentage_fee = (amount * FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return max(percentage_fee, MINIMUM_FEE)
