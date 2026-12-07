from decimal import Decimal

import pytest

from app.fees import calculate_fee


@pytest.mark.parametrize(
    ("amount", "expected_fee"),
    [
        ("10.00", "2.00"),
        ("50.00", "2.00"),
        ("66.67", "2.00"),
        ("100.00", "3.00"),
        ("1000.00", "30.00"),
    ],
)
def test_calculate_fee_for_brief_examples(amount: str, expected_fee: str) -> None:
    assert calculate_fee(Decimal(amount)) == Decimal(expected_fee)


def test_calculate_fee_rejects_negative_amount() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        calculate_fee(Decimal("-1.00"))
