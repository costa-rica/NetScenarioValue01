from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Mortgage:
    principal_balance: float
    annual_interest_rate: float
    required_monthly_payment: float
    additional_monthly_prepayment: float = 0.0
    remaining_term_months: Optional[int] = None


@dataclass
class Property:
    current_value: float
    annual_appreciation_rate: float
    mortgage: Optional[Mortgage] = None


@dataclass
class Investment:
    initial_balance: float
    monthly_contribution: float
    annual_return_rate: float
    contribution_timing: str = "end_of_month"  # "end_of_month" or "beginning_of_month"


@dataclass
class SecondHomeExtras:
    annual_net_rental_cash_flow: float = 0.0
    annual_insurance: float = 0.0
    annual_taxes: float = 0.0
    annual_maintenance: float = 0.0
    annual_hoa: float = 0.0
    preference_value: float = 0.0


@dataclass
class GlobalInputs:
    analysis_horizon_years: int
    annual_inflation_rate: float
    annual_sp500_return: float
    display_mode: str = "nominal"  # "nominal" or "real"


@dataclass
class Scenario:
    name: str
    global_inputs: GlobalInputs
    first_home: Property
    investment: Investment
    include_second_home: bool = False
    second_home: Optional[Property] = None
    second_home_extras: Optional[SecondHomeExtras] = None
