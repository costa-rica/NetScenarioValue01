import pytest
from app.models.models import (
    Scenario, GlobalInputs, Property, Mortgage, Investment
)
from app.calc.validation import validate_scenario, validate_mortgage, validate_investment, validate_property


def make_valid_scenario():
    return Scenario(
        name="Valid",
        global_inputs=GlobalInputs(
            analysis_horizon_years=10,
            annual_inflation_rate=0.025,
            annual_sp500_return=0.08,
            display_mode="nominal",
        ),
        first_home=Property(
            current_value=350000,
            annual_appreciation_rate=0.03,
            mortgage=Mortgage(
                principal_balance=224000,
                annual_interest_rate=0.035,
                required_monthly_payment=1400,
                additional_monthly_prepayment=0,
            ),
        ),
        investment=Investment(
            initial_balance=50000,
            monthly_contribution=1500,
            annual_return_rate=0.08,
        ),
        include_second_home=False,
    )


def test_valid_scenario_has_no_errors():
    errors = validate_scenario(make_valid_scenario())
    assert errors == []


def test_invalid_horizon():
    s = make_valid_scenario()
    s.global_inputs.analysis_horizon_years = 0
    errors = validate_scenario(s)
    assert any("analysis_horizon_years" in e for e in errors)


def test_negative_horizon():
    s = make_valid_scenario()
    s.global_inputs.analysis_horizon_years = -5
    errors = validate_scenario(s)
    assert any("analysis_horizon_years" in e for e in errors)


def test_negative_inflation():
    s = make_valid_scenario()
    s.global_inputs.annual_inflation_rate = -0.01
    errors = validate_scenario(s)
    assert any("inflation" in e for e in errors)


def test_invalid_display_mode():
    s = make_valid_scenario()
    s.global_inputs.display_mode = "fancy"
    errors = validate_scenario(s)
    assert any("display_mode" in e for e in errors)


def test_negative_principal_balance():
    s = make_valid_scenario()
    s.first_home.mortgage.principal_balance = -1000
    errors = validate_scenario(s)
    assert any("principal_balance" in e for e in errors)


def test_interest_rate_above_one():
    s = make_valid_scenario()
    s.first_home.mortgage.annual_interest_rate = 1.5
    errors = validate_scenario(s)
    assert any("annual_interest_rate" in e for e in errors)


def test_negative_monthly_payment():
    s = make_valid_scenario()
    s.first_home.mortgage.required_monthly_payment = -100
    errors = validate_scenario(s)
    assert any("required_monthly_payment" in e for e in errors)


def test_negative_property_value():
    s = make_valid_scenario()
    s.first_home.current_value = -1
    errors = validate_scenario(s)
    assert any("current_value" in e for e in errors)


def test_negative_investment_balance():
    s = make_valid_scenario()
    s.investment.initial_balance = -500
    errors = validate_scenario(s)
    assert any("initial_balance" in e for e in errors)


def test_invalid_contribution_timing():
    s = make_valid_scenario()
    s.investment.contribution_timing = "weekly"
    errors = validate_scenario(s)
    assert any("contribution_timing" in e for e in errors)


def test_second_home_enabled_without_data():
    s = make_valid_scenario()
    s.include_second_home = True
    s.second_home = None
    errors = validate_scenario(s)
    assert any("second_home" in e for e in errors)


def test_second_home_disabled_ignores_second_home_fields():
    s = make_valid_scenario()
    s.include_second_home = False
    s.second_home = None  # No second home data — should be fine
    errors = validate_scenario(s)
    assert errors == []
