"""BR-4: totals, averages and rounding.

The examples come from the scenarios in M1, or are marked as the agent's own. The worked examples
in the test strategy (A1 to A6, T1, T2) are for Huy to calculate by hand and then add here.
"""

from decimal import Decimal
from fractions import Fraction

import pytest

from vingrade.grading.scoring import average, round_half_up, total


def decimals(*values: str) -> list[Decimal]:
    return [Decimal(value) for value in values]


def test_average_of_us08() -> None:
    assert average(decimals("8.5", "8", "6")) == Fraction("7.5")
    assert average(decimals("8", "6")) == 7


def test_nothing_to_average() -> None:
    assert average([]) is None


def test_a_criterion_without_a_score_adds_nothing() -> None:
    assert total([Decimal("1.5"), None, Decimal("2")]) == Decimal("3.5")
    assert total([]) == 0


@pytest.mark.parametrize(
    ("value", "shown"),
    [
        (Fraction(14, 3), "4.67"),  # US-10
        # The agent's own examples: exactly half goes up, also after an even digit.
        (Decimal("0.125"), "0.13"),
        (Decimal("0.135"), "0.14"),
        (Decimal("2.675"), "2.68"),
        (Fraction(1, 3), "0.33"),
        (Decimal("5"), "5"),
        (Decimal("0"), "0"),
    ],
)
def test_round_half_up(value: Fraction | Decimal, shown: str) -> None:
    assert round_half_up(value) == Decimal(shown)


def test_criterion_averages_add_up_exactly_to_the_average_of_the_totals() -> None:
    """With decimals cut off after some digits, a sum just below half would be rounded down."""
    first, second = decimals("1", "1", "2"), decimals("0.125", "0.125", "1.125")
    totals = [a + b for a, b in zip(first, second, strict=True)]
    parts = [average(first), average(second)]

    assert sum(part for part in parts if part is not None) == average(totals)
