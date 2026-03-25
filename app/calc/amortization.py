from dataclasses import dataclass
from typing import List
from app.models.models import Mortgage


@dataclass
class AmortizationMonth:
    month: int
    payment: float
    principal: float
    interest: float
    balance: float


@dataclass
class AmortizationResult:
    schedule: List[AmortizationMonth]
    total_payment: float
    total_interest: float
    total_principal: float
    remaining_balance: float
    months_to_payoff: int  # None if not paid off within horizon


def calculate_amortization(mortgage: Mortgage, horizon_months: int) -> AmortizationResult:
    """
    Calculate month-by-month amortization for a mortgage over the analysis horizon.
    Stops when balance reaches zero or horizon ends.
    """
    monthly_rate = mortgage.annual_interest_rate / 12
    total_monthly_payment = mortgage.required_monthly_payment + mortgage.additional_monthly_prepayment
    balance = mortgage.principal_balance
    schedule = []
    total_payment = 0.0
    total_interest = 0.0
    total_principal = 0.0
    months_to_payoff = None

    for month in range(1, horizon_months + 1):
        if balance <= 0:
            break

        interest = balance * monthly_rate
        principal_due = total_monthly_payment - interest

        # Guard against overpayment on final payment
        if principal_due >= balance:
            principal_due = balance
            actual_payment = interest + principal_due
        else:
            actual_payment = total_monthly_payment

        balance -= principal_due
        if balance < 0:
            balance = 0.0

        total_payment += actual_payment
        total_interest += interest
        total_principal += principal_due

        schedule.append(AmortizationMonth(
            month=month,
            payment=round(actual_payment, 2),
            principal=round(principal_due, 2),
            interest=round(interest, 2),
            balance=round(balance, 2),
        ))

        if balance == 0:
            months_to_payoff = month
            break

    return AmortizationResult(
        schedule=schedule,
        total_payment=round(total_payment, 2),
        total_interest=round(total_interest, 2),
        total_principal=round(total_principal, 2),
        remaining_balance=round(balance, 2),
        months_to_payoff=months_to_payoff,
    )
