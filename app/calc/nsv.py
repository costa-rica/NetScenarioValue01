from dataclasses import dataclass
from typing import Optional
from app.models.models import Scenario
from app.calc.amortization import calculate_amortization, AmortizationResult
from app.calc.property import project_property_value, calculate_property_equity
from app.calc.investment import calculate_investment_fv


@dataclass
class ScenarioResult:
    scenario_name: str

    # Summary metrics
    net_scenario_value: float
    real_net_scenario_value: Optional[float]

    investment_future_value: float
    first_home_total_payment: float
    first_home_equity: float
    first_home_future_value: float

    second_home_total_payment: float
    second_home_equity: float
    second_home_future_value: float
    net_second_home_cash_flow: float
    preference_value: float

    # Supporting metrics
    first_home_total_interest: float
    first_home_remaining_balance: float
    first_home_months_to_payoff: Optional[int]

    second_home_total_interest: float
    second_home_remaining_balance: float
    second_home_months_to_payoff: Optional[int]

    total_invested_contributions: float
    total_mortgage_payments: float

    # Amortization schedules (preserved for charts/tables)
    first_home_amortization: AmortizationResult
    second_home_amortization: Optional[AmortizationResult]

    display_mode: str


def calculate_net_second_home_cash_flow(extras, horizon_years: int) -> float:
    """
    Net Second Home Cash Flow = total rental inflows - total non-mortgage ownership costs
    over the analysis horizon.
    """
    annual_costs = (
        extras.annual_insurance
        + extras.annual_taxes
        + extras.annual_maintenance
        + extras.annual_hoa
    )
    annual_net = extras.annual_net_rental_cash_flow - annual_costs
    return round(annual_net * horizon_years, 2)


def adjust_for_inflation(nominal_value: float, annual_inflation_rate: float, years: int) -> float:
    """Convert a nominal future value to real (present-dollar) terms."""
    if annual_inflation_rate == 0:
        return round(nominal_value, 2)
    return round(nominal_value / (1 + annual_inflation_rate) ** years, 2)


def calculate_scenario(scenario: Scenario) -> ScenarioResult:
    """
    Execute the full Net Scenario Value calculation for a scenario.
    Follows the calculation order defined in the spec (section 13).
    """
    horizon_years = scenario.global_inputs.analysis_horizon_years
    horizon_months = horizon_years * 12
    inflation_rate = scenario.global_inputs.annual_inflation_rate
    display_mode = scenario.global_inputs.display_mode

    # Step 1: Amortize first home mortgage
    first_amort = calculate_amortization(scenario.first_home.mortgage, horizon_months)

    # Step 2: Amortize second home mortgage if enabled
    second_amort = None
    if scenario.include_second_home and scenario.second_home and scenario.second_home.mortgage:
        second_amort = calculate_amortization(scenario.second_home.mortgage, horizon_months)

    # Step 3: Project first home property value
    fv_home1 = project_property_value(scenario.first_home, horizon_years)

    # Step 4: Project second home property value if enabled
    fv_home2 = 0.0
    if scenario.include_second_home and scenario.second_home:
        fv_home2 = project_property_value(scenario.second_home, horizon_years)

    # Step 5: Calculate property equity
    equity_home1 = calculate_property_equity(fv_home1, first_amort.remaining_balance)
    equity_home2 = 0.0
    if second_amort is not None:
        equity_home2 = calculate_property_equity(fv_home2, second_amort.remaining_balance)
    elif scenario.include_second_home and scenario.second_home:
        # No mortgage on second home
        equity_home2 = fv_home2

    # Step 6: Calculate investment future value
    inv_result = calculate_investment_fv(scenario.investment, horizon_months)
    investment_fv = inv_result["future_value"]

    # Step 7: Sum second-home auxiliary cash flows
    net_second_home_cf = 0.0
    preference_value = 0.0
    if scenario.include_second_home and scenario.second_home_extras:
        net_second_home_cf = calculate_net_second_home_cash_flow(
            scenario.second_home_extras, horizon_years
        )
        preference_value = scenario.second_home_extras.preference_value

    # Step 8: Apply NSV formula
    total_payment_home1 = first_amort.total_payment
    total_payment_home2 = second_amort.total_payment if second_amort else 0.0

    nsv = (
        investment_fv
        + equity_home1
        + equity_home2
        - total_payment_home1
        - total_payment_home2
        + net_second_home_cf
        + preference_value
    )

    # Step 9: Inflation adjustment
    real_nsv = None
    if display_mode == "real":
        real_nsv = adjust_for_inflation(nsv, inflation_rate, horizon_years)

    return ScenarioResult(
        scenario_name=scenario.name,
        net_scenario_value=round(nsv, 2),
        real_net_scenario_value=real_nsv,
        investment_future_value=investment_fv,
        first_home_total_payment=total_payment_home1,
        first_home_equity=equity_home1,
        first_home_future_value=fv_home1,
        second_home_total_payment=total_payment_home2,
        second_home_equity=equity_home2,
        second_home_future_value=fv_home2,
        net_second_home_cash_flow=net_second_home_cf,
        preference_value=preference_value,
        first_home_total_interest=first_amort.total_interest,
        first_home_remaining_balance=first_amort.remaining_balance,
        first_home_months_to_payoff=first_amort.months_to_payoff,
        second_home_total_interest=second_amort.total_interest if second_amort else 0.0,
        second_home_remaining_balance=second_amort.remaining_balance if second_amort else 0.0,
        second_home_months_to_payoff=second_amort.months_to_payoff if second_amort else None,
        total_invested_contributions=inv_result["total_contributions"],
        total_mortgage_payments=round(total_payment_home1 + total_payment_home2, 2),
        first_home_amortization=first_amort,
        second_home_amortization=second_amort,
        display_mode=display_mode,
    )
