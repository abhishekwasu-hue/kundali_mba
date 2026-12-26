"""C4.3: the income-planning projection. Only the user's own numbers go in; nothing is predicted."""

from datetime import date

MAX_MONTHS = 600


def _month(start: date, n: int) -> date:
    y, m = divmod(start.year * 12 + start.month - 1 + n, 12)
    return date(y, m + 1, 1)


def project(capital: float, monthly_return: float, reinvest_share: float, monthly_topup: float = 0.0,
            months: int = 60, start: date | None = None, scenarios: list[dict] | None = None) -> dict:  # fmt: skip
    """Month by month. Returns and shares are fractions (0.02 = 2%). `scenarios`: the user's own returns for spans,
    [{start, end, monthly_return}], end excluded; the first that covers a month's first day is used. A share of
    every profit is reinvested and the rest taken out; a loss comes out of the capital."""
    if capital < 0 or monthly_topup < 0:
        raise ValueError("capital and top-up may not be negative")
    if not 0 <= reinvest_share <= 1:
        raise ValueError("reinvest_share is a fraction from 0 to 1")
    if not 1 <= months <= MAX_MONTHS:
        raise ValueError(f"months is from 1 to {MAX_MONTHS}")
    spans = list(scenarios or [])
    if any(not -1 <= r <= 1 for r in [monthly_return, *(s["monthly_return"] for s in spans)]):
        raise ValueError("a monthly return is a fraction from -1 to 1")
    if spans and start is None:
        raise ValueError("scenarios need a start date")
    rows, balance, taken, added = [], float(capital), 0.0, 0.0
    for n in range(months):
        day = _month(start, n) if start else None
        rate = next((s["monthly_return"] for s in spans if s["start"] <= day < s["end"]), monthly_return)
        profit = balance * rate
        out = profit * (1 - reinvest_share) if profit > 0 else 0.0
        opening, balance = balance, max(0.0, balance + profit - out + monthly_topup)
        taken += out
        added += monthly_topup
        rows.append(
            {
                "month": n + 1, "date": day, "opening": round(opening, 2), "monthly_return": rate,
                "profit": round(profit, 2), "taken_out": round(out, 2), "topup": round(monthly_topup, 2),
                "closing": round(balance, 2),
            }
        )  # fmt: skip
    return {
        "basis": "user_numbers", "is_prediction": False, "months": rows,
        "totals": {"closing": round(balance, 2), "taken_out": round(taken, 2), "added": round(added, 2)},
    }  # fmt: skip
