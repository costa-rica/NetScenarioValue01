import pytest
from app.models.models import Mortgage
from app.calc.amortization import calculate_amortization


def make_mortgage(**kwargs):
    defaults = dict(
        principal_balance=100000,
        annual_interest_rate=0.06,
        required_monthly_payment=600,
        additional_monthly_prepayment=0,
        remaining_term_months=360,
    )
    defaults.update(kwargs)
    return Mortgage(**defaults)


def test_basic_amortization_reduces_balance():
    m = make_mortgage()
    result = calculate_amortization(m, 12)
    assert result.remaining_balance < 100000
    assert result.total_payment > 0
    assert result.total_interest > 0
    assert result.total_principal > 0


def test_total_payment_equals_principal_plus_interest():
    m = make_mortgage()
    result = calculate_amortization(m, 12)
    assert abs(result.total_payment - (result.total_principal + result.total_interest)) < 0.02


def test_early_payoff_with_large_prepayment():
    # Large prepayment should pay off loan well before 360 months
    m = make_mortgage(additional_monthly_prepayment=5000)
    result = calculate_amortization(m, 360)
    assert result.remaining_balance == 0.0
    assert result.months_to_payoff is not None
    assert result.months_to_payoff < 360


def test_no_payoff_within_horizon():
    # Low payment, short horizon — loan not paid off
    m = make_mortgage(principal_balance=500000, required_monthly_payment=1000, annual_interest_rate=0.05)
    result = calculate_amortization(m, 12)
    assert result.remaining_balance > 0
    assert result.months_to_payoff is None


def test_zero_interest_rate():
    m = make_mortgage(annual_interest_rate=0.0, required_monthly_payment=1000)
    result = calculate_amortization(m, 100)
    assert result.total_interest == 0.0
    assert result.months_to_payoff == 100  # 100000 / 1000 = 100 months


def test_zero_balance():
    m = make_mortgage(principal_balance=0)
    result = calculate_amortization(m, 12)
    assert result.total_payment == 0.0
    assert result.remaining_balance == 0.0
    assert len(result.schedule) == 0


def test_final_payment_does_not_overpay():
    # Exact payoff — the last payment should not exceed balance + interest
    m = make_mortgage(principal_balance=1200, annual_interest_rate=0.0, required_monthly_payment=1000)
    result = calculate_amortization(m, 24)
    assert result.remaining_balance == 0.0
    # Total paid should equal exactly the principal (no interest at 0%)
    assert abs(result.total_payment - 1200) < 0.01


def test_schedule_row_count():
    m = make_mortgage(principal_balance=10000, required_monthly_payment=500, annual_interest_rate=0.05)
    result = calculate_amortization(m, 24)
    assert len(result.schedule) <= 24
    assert len(result.schedule) == result.months_to_payoff or result.months_to_payoff is None


def test_prepayment_reduces_total_interest():
    m_no_extra = make_mortgage()
    m_with_extra = make_mortgage(additional_monthly_prepayment=200)
    r_no_extra = calculate_amortization(m_no_extra, 360)
    r_with_extra = calculate_amortization(m_with_extra, 360)
    assert r_with_extra.total_interest < r_no_extra.total_interest
