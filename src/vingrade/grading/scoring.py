"""Totals, averages and rounding (BR-4).

Scores are exact decimals. Averages are exact fractions, because a value such as 14/3 has no exact
decimal form. Rounding happens once, when a number is shown, never on the way.
"""

from collections.abc import Iterable, Sequence
from decimal import Decimal
from fractions import Fraction
from math import floor

from vingrade.grading.models import Mark


def total(points: Iterable[Decimal | None]) -> Decimal:
    """The sum of the criterion scores. A criterion without a score adds nothing."""
    return sum((one for one in points if one is not None), Decimal(0))


def mark_total(mark: Mark) -> Decimal:
    return total(score.points for score in mark.scores)


def average(values: Sequence[Decimal]) -> Fraction | None:
    """The mean, or None when there is nothing to average."""
    if not values:
        return None
    return sum((Fraction(value) for value in values), Fraction(0)) / len(values)


def round_half_up(value: Fraction | Decimal) -> Decimal:
    """Two decimals, and exactly half goes up. Python's own round() would go to the even digit."""
    hundredths = floor(Fraction(value) * 100 + Fraction(1, 2))
    return Decimal(hundredths) / 100


def disagreement(totals: Sequence[Decimal], maximum: Decimal) -> Decimal | None:
    """The difference between the highest and lowest total, if it is large enough to point out.

    More than 20% of the rubric maximum, so exactly 20% is not pointed out (BR-5).
    """
    if len(totals) < 2:
        return None
    difference = max(totals) - min(totals)
    return difference if difference * 5 > maximum else None
