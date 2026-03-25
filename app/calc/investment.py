from app.models.models import Investment


def calculate_investment_fv(investment: Investment, horizon_months: int) -> dict:
    """
    Calculate the future value of an investment account using monthly compounding.

    Returns a dict with:
      - future_value: total FV at horizon
      - fv_initial: FV of the initial balance
      - fv_contributions: FV of monthly contributions
      - total_contributions: total cash contributed (not including initial)
    """
    r = investment.annual_return_rate / 12
    n = horizon_months
    initial = investment.initial_balance
    c = investment.monthly_contribution
    timing = investment.contribution_timing

    if r == 0:
        fv_initial = initial
        fv_contributions = c * n
    else:
        fv_initial = initial * (1 + r) ** n

        if timing == "beginning_of_month":
            # Annuity due: contributions grow one extra period
            fv_contributions = c * (((1 + r) ** n - 1) / r) * (1 + r)
        else:
            # Ordinary annuity (end of month)
            fv_contributions = c * (((1 + r) ** n - 1) / r)

    total_contributions = c * n

    return {
        "future_value": round(fv_initial + fv_contributions, 2),
        "fv_initial": round(fv_initial, 2),
        "fv_contributions": round(fv_contributions, 2),
        "total_contributions": round(total_contributions, 2),
    }
