import pytest
from app.models.models import Investment
from app.calc.investment import calculate_investment_fv


def test_end_of_month_known_value():
    # FV of $1000 initial at 12% annual / 12 months for 12 months, no contributions
    # FV = 1000 * (1.01)^12 = 1126.83
    inv = Investment(initial_balance=1000, monthly_contribution=0, annual_return_rate=0.12)
    result = calculate_investment_fv(inv, 12)
    assert abs(result["future_value"] - 1126.83) < 0.10


def test_contributions_end_of_month():
    # $100/month at 12% annual for 12 months (ordinary annuity)
    # FV = 100 * ((1.01^12 - 1) / 0.01) = 100 * 12.6825 = 1268.25
    inv = Investment(initial_balance=0, monthly_contribution=100, annual_return_rate=0.12)
    result = calculate_investment_fv(inv, 12)
    assert abs(result["future_value"] - 1268.25) < 0.10


def test_contributions_beginning_of_month():
    # Annuity due grows one extra period vs ordinary annuity
    inv_end = Investment(initial_balance=0, monthly_contribution=100, annual_return_rate=0.12, contribution_timing="end_of_month")
    inv_beg = Investment(initial_balance=0, monthly_contribution=100, annual_return_rate=0.12, contribution_timing="beginning_of_month")
    r_end = calculate_investment_fv(inv_end, 12)
    r_beg = calculate_investment_fv(inv_beg, 12)
    assert r_beg["future_value"] > r_end["future_value"]


def test_zero_return_rate():
    inv = Investment(initial_balance=500, monthly_contribution=100, annual_return_rate=0.0)
    result = calculate_investment_fv(inv, 10)
    assert result["future_value"] == 500 + 100 * 10


def test_total_contributions_tracked():
    inv = Investment(initial_balance=0, monthly_contribution=200, annual_return_rate=0.07)
    result = calculate_investment_fv(inv, 24)
    assert result["total_contributions"] == 200 * 24


def test_initial_plus_contributions():
    inv = Investment(initial_balance=10000, monthly_contribution=500, annual_return_rate=0.08)
    result = calculate_investment_fv(inv, 120)
    assert result["future_value"] > 10000 + 500 * 120  # Growth must exceed simple sum
    assert result["fv_initial"] > 10000
    assert result["fv_contributions"] > 500 * 120
