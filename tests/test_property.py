import pytest
from app.models.models import Property, Mortgage
from app.calc.property import project_property_value, calculate_property_equity


def test_property_value_projection_basic():
    # 350000 * (1.03)^10 = 470370.73
    prop = Property(current_value=350000, annual_appreciation_rate=0.03)
    fv = project_property_value(prop, 10)
    assert abs(fv - 470370.73) < 1.0


def test_property_value_zero_appreciation():
    prop = Property(current_value=300000, annual_appreciation_rate=0.0)
    fv = project_property_value(prop, 20)
    assert fv == 300000.0


def test_property_equity_calculation():
    equity = calculate_property_equity(500000, 150000)
    assert equity == 350000.0


def test_property_equity_fully_paid():
    equity = calculate_property_equity(400000, 0)
    assert equity == 400000.0


def test_property_equity_underwater():
    # Edge case: value dropped below balance
    equity = calculate_property_equity(200000, 250000)
    assert equity == -50000.0


def test_property_value_positive_growth():
    prop = Property(current_value=100000, annual_appreciation_rate=0.05)
    fv = project_property_value(prop, 1)
    assert abs(fv - 105000) < 0.01
