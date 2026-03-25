from app.models.models import Property


def project_property_value(prop: Property, horizon_years: int) -> float:
    """
    Project future property value using annual compounding.
    Future Value = Current Value * (1 + annual_appreciation_rate) ^ years
    """
    return round(prop.current_value * (1 + prop.annual_appreciation_rate) ** horizon_years, 2)


def calculate_property_equity(future_value: float, remaining_balance: float) -> float:
    """
    Equity = Future Property Value - Remaining Mortgage Balance
    """
    return round(future_value - remaining_balance, 2)
