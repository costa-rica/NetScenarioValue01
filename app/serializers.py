"""
Convert between raw JSON dicts (from API requests) and domain model dataclasses.
"""
from app.models.models import (
    Mortgage, Property, Investment, SecondHomeExtras, GlobalInputs, Scenario
)


def dict_to_mortgage(d: dict) -> Mortgage:
    return Mortgage(
        principal_balance=float(d["principal_balance"]),
        annual_interest_rate=float(d["annual_interest_rate"]),
        required_monthly_payment=float(d["required_monthly_payment"]),
        additional_monthly_prepayment=float(d.get("additional_monthly_prepayment", 0)),
        remaining_term_months=int(d["remaining_term_months"]) if d.get("remaining_term_months") is not None else None,
    )


def dict_to_property(d: dict) -> Property:
    mortgage = dict_to_mortgage(d["mortgage"]) if d.get("mortgage") else None
    return Property(
        current_value=float(d["current_value"]),
        annual_appreciation_rate=float(d["annual_appreciation_rate"]),
        mortgage=mortgage,
    )


def dict_to_investment(d: dict) -> Investment:
    return Investment(
        initial_balance=float(d["initial_balance"]),
        monthly_contribution=float(d["monthly_contribution"]),
        annual_return_rate=float(d.get("annual_return_rate", d.get("annual_sp500_return", 0))),
        contribution_timing=d.get("contribution_timing", "end_of_month"),
    )


def dict_to_second_home_extras(d: dict) -> SecondHomeExtras:
    return SecondHomeExtras(
        annual_net_rental_cash_flow=float(d.get("annual_net_rental_cash_flow", 0)),
        annual_insurance=float(d.get("annual_insurance", 0)),
        annual_taxes=float(d.get("annual_taxes", 0)),
        annual_maintenance=float(d.get("annual_maintenance", 0)),
        annual_hoa=float(d.get("annual_hoa", 0)),
        preference_value=float(d.get("preference_value", 0)),
    )


def dict_to_scenario(d: dict) -> Scenario:
    g = d["global_inputs"]
    global_inputs = GlobalInputs(
        analysis_horizon_years=int(g["analysis_horizon_years"]),
        annual_inflation_rate=float(g["annual_inflation_rate"]),
        annual_sp500_return=float(g["annual_sp500_return"]),
        display_mode=g.get("display_mode", "nominal"),
    )

    first_home = dict_to_property(d["first_home"])

    # Investment: fall back to global S&P return if not overridden
    inv_data = d["investment"].copy()
    if "annual_return_rate" not in inv_data:
        inv_data["annual_return_rate"] = g["annual_sp500_return"]
    investment = dict_to_investment(inv_data)

    include_second_home = bool(d.get("include_second_home", False))
    second_home = None
    second_home_extras = None
    if include_second_home and d.get("second_home"):
        second_home = dict_to_property(d["second_home"])
        if d.get("second_home_extras"):
            second_home_extras = dict_to_second_home_extras(d["second_home_extras"])
        else:
            second_home_extras = SecondHomeExtras()

    return Scenario(
        name=d.get("name", "Unnamed Scenario"),
        global_inputs=global_inputs,
        first_home=first_home,
        investment=investment,
        include_second_home=include_second_home,
        second_home=second_home,
        second_home_extras=second_home_extras,
    )


def scenario_result_to_dict(result) -> dict:
    return {
        "scenario_name": result.scenario_name,
        "summary": {
            "net_scenario_value": result.net_scenario_value,
            "real_net_scenario_value": result.real_net_scenario_value,
            "investment_future_value": result.investment_future_value,
            "first_home_total_payment": result.first_home_total_payment,
            "first_home_equity": result.first_home_equity,
            "first_home_future_value": result.first_home_future_value,
            "second_home_total_payment": result.second_home_total_payment,
            "second_home_equity": result.second_home_equity,
            "second_home_future_value": result.second_home_future_value,
            "net_second_home_cash_flow": result.net_second_home_cash_flow,
            "preference_value": result.preference_value,
        },
        "supporting": {
            "first_home_total_interest": result.first_home_total_interest,
            "first_home_remaining_balance": result.first_home_remaining_balance,
            "first_home_months_to_payoff": result.first_home_months_to_payoff,
            "second_home_total_interest": result.second_home_total_interest,
            "second_home_remaining_balance": result.second_home_remaining_balance,
            "second_home_months_to_payoff": result.second_home_months_to_payoff,
            "total_invested_contributions": result.total_invested_contributions,
            "total_mortgage_payments": result.total_mortgage_payments,
        },
        "display_mode": result.display_mode,
    }
