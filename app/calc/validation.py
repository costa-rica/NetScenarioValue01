from typing import List
from app.models.models import Scenario, Mortgage, Property, Investment


def validate_mortgage(mortgage: Mortgage, label: str) -> List[str]:
    errors = []
    if mortgage.principal_balance < 0:
        errors.append(f"{label}: principal_balance must be non-negative.")
    if not (0 <= mortgage.annual_interest_rate <= 1):
        errors.append(f"{label}: annual_interest_rate must be between 0 and 1.")
    if mortgage.required_monthly_payment < 0:
        errors.append(f"{label}: required_monthly_payment must be non-negative.")
    if mortgage.additional_monthly_prepayment < 0:
        errors.append(f"{label}: additional_monthly_prepayment must be non-negative.")
    if mortgage.remaining_term_months is not None and mortgage.remaining_term_months <= 0:
        errors.append(f"{label}: remaining_term_months must be positive if provided.")
    return errors


def validate_property(prop: Property, label: str) -> List[str]:
    errors = []
    if prop.current_value < 0:
        errors.append(f"{label}: current_value must be non-negative.")
    if prop.annual_appreciation_rate < 0:
        errors.append(f"{label}: annual_appreciation_rate must be non-negative.")
    if prop.mortgage:
        errors.extend(validate_mortgage(prop.mortgage, f"{label} mortgage"))
    return errors


def validate_investment(investment: Investment) -> List[str]:
    errors = []
    if investment.initial_balance < 0:
        errors.append("Investment: initial_balance must be non-negative.")
    if investment.monthly_contribution < 0:
        errors.append("Investment: monthly_contribution must be non-negative.")
    if not (0 <= investment.annual_return_rate <= 1):
        errors.append("Investment: annual_return_rate must be between 0 and 1.")
    if investment.contribution_timing not in ("end_of_month", "beginning_of_month"):
        errors.append("Investment: contribution_timing must be 'end_of_month' or 'beginning_of_month'.")
    return errors


def validate_scenario(scenario: Scenario) -> List[str]:
    errors = []

    g = scenario.global_inputs
    if g.analysis_horizon_years <= 0:
        errors.append("Global: analysis_horizon_years must be greater than zero.")
    if g.annual_inflation_rate < 0:
        errors.append("Global: annual_inflation_rate must be non-negative.")
    if not (0 <= g.annual_sp500_return <= 1):
        errors.append("Global: annual_sp500_return must be between 0 and 1.")
    if g.display_mode not in ("nominal", "real"):
        errors.append("Global: display_mode must be 'nominal' or 'real'.")

    errors.extend(validate_property(scenario.first_home, "First home"))
    errors.extend(validate_investment(scenario.investment))

    if scenario.include_second_home:
        if scenario.second_home is None:
            errors.append("Second home: include_second_home is True but no second_home data provided.")
        else:
            errors.extend(validate_property(scenario.second_home, "Second home"))

    return errors
