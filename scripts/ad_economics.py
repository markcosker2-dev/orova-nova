"""Break-even ad numbers (marketing-intel KB P-ECO-01). No network, no side effects.

    python scripts/ad_economics.py 4000 0.10 0.25
    (gross profit per job, lead-to-client rate, booked-to-sold rate)
"""
from __future__ import annotations

import sys


def _check(profit: float, rate: float) -> None:
    if profit <= 0:
        raise ValueError("gross profit per job must be above 0")
    if not 0 < rate <= 1:
        raise ValueError("a close rate is a fraction above 0 and at most 1 (20% is 0.2)")


def breakeven_cpl(gross_profit_per_job: float, lead_to_client_rate: float) -> float:
    """Most a lead can cost before the first job loses money."""
    _check(gross_profit_per_job, lead_to_client_rate)
    return round(gross_profit_per_job * lead_to_client_rate, 2)


def breakeven_cost_per_booked(gross_profit_per_job: float, booked_to_sold_rate: float) -> float:
    """Most a booked visit can cost before the first job loses money."""
    _check(gross_profit_per_job, booked_to_sold_rate)
    return round(gross_profit_per_job * booked_to_sold_rate, 2)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    profit, lead_rate, booked_rate = (float(a) for a in argv)
    print(f"break-even cost per lead: {breakeven_cpl(profit, lead_rate):.2f}")
    print(f"break-even cost per booked visit: {breakeven_cost_per_booked(profit, booked_rate):.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
