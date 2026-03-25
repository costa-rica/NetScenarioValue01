import pytest
from app.models.models import (
    Scenario, GlobalInputs, Property, Mortgage, Investment, SecondHomeExtras
)
from app.calc.nsv import calculate_scenario, adjust_for_inflation


def make_reference_scenario():
    """
    Reference scenario with known structure for verifying the NSV formula.
    First home: $224k balance, 3.5% rate, $1400/mo required, $0 prepayment, $350k value, 3% appreciation
    Investment: $50k initial, $1500/mo, 8% return, end of month
    Horizon: 10 years, 2.5% inflation, nominal output
    """
    return Scenario(
        name="Reference",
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
            contribution_timing="end_of_month",
        ),
        include_second_home=False,
    )


def test_nsv_returns_result():
    scenario = make_reference_scenario()
    result = calculate_scenario(scenario)
    assert result is not None
    assert result.scenario_name == "Reference"


def test_nsv_components_are_positive():
    scenario = make_reference_scenario()
    result = calculate_scenario(scenario)
    assert result.investment_future_value > 0
    assert result.first_home_equity > 0
    assert result.first_home_total_payment > 0
    assert result.first_home_future_value > 350000  # Appreciation


def test_nsv_formula_consistency():
    scenario = make_reference_scenario()
    result = calculate_scenario(scenario)
    expected_nsv = (
        result.investment_future_value
        + result.first_home_equity
        + result.second_home_equity
        - result.first_home_total_payment
        - result.second_home_total_payment
        + result.net_second_home_cash_flow
        + result.preference_value
    )
    assert abs(result.net_scenario_value - expected_nsv) < 0.10


def test_nsv_no_second_home_terms_are_zero():
    scenario = make_reference_scenario()
    result = calculate_scenario(scenario)
    assert result.second_home_total_payment == 0.0
    assert result.second_home_equity == 0.0
    assert result.net_second_home_cash_flow == 0.0
    assert result.preference_value == 0.0
    assert result.second_home_amortization is None


def test_nsv_with_second_home():
    scenario = make_reference_scenario()
    scenario.include_second_home = True
    scenario.second_home = Property(
        current_value=250000,
        annual_appreciation_rate=0.03,
        mortgage=Mortgage(
            principal_balance=200000,
            annual_interest_rate=0.04,
            required_monthly_payment=1200,
            additional_monthly_prepayment=0,
        ),
    )
    scenario.second_home_extras = SecondHomeExtras(
        annual_net_rental_cash_flow=6000,
        annual_insurance=1200,
        annual_taxes=3000,
        annual_maintenance=500,
        annual_hoa=0,
        preference_value=25000,
    )
    result = calculate_scenario(scenario)
    assert result.second_home_total_payment > 0
    assert result.second_home_equity > 0
    assert result.preference_value == 25000
    assert result.second_home_amortization is not None


def test_real_nsv_is_less_than_nominal():
    scenario = make_reference_scenario()
    scenario.global_inputs.display_mode = "real"
    result = calculate_scenario(scenario)
    assert result.real_net_scenario_value is not None
    assert result.real_net_scenario_value < result.net_scenario_value


def test_nominal_mode_has_no_real_nsv():
    scenario = make_reference_scenario()
    result = calculate_scenario(scenario)
    assert result.real_net_scenario_value is None


def test_adjust_for_inflation():
    # 1000 nominal / (1.025)^10 ≈ 781.20
    real = adjust_for_inflation(1000, 0.025, 10)
    assert abs(real - 781.20) < 1.0


def test_adjust_for_inflation_zero_rate():
    real = adjust_for_inflation(5000, 0.0, 10)
    assert real == 5000.0


def test_prepayment_scenario_lower_interest():
    base = make_reference_scenario()
    prepay = make_reference_scenario()
    prepay.name = "Prepay"
    prepay.first_home.mortgage.additional_monthly_prepayment = 500

    r_base = calculate_scenario(base)
    r_prepay = calculate_scenario(prepay)
    assert r_prepay.first_home_total_interest < r_base.first_home_total_interest
