import pytest
from app.calc.nsv import adjust_for_inflation


def test_inflation_reduces_value():
    real = adjust_for_inflation(100000, 0.03, 10)
    assert real < 100000


def test_inflation_known_value():
    # 100000 / (1.03)^10 = 74409.39
    real = adjust_for_inflation(100000, 0.03, 10)
    assert abs(real - 74409.39) < 1.0


def test_inflation_zero_rate_unchanged():
    real = adjust_for_inflation(50000, 0.0, 20)
    assert real == 50000.0


def test_inflation_one_year():
    # 1000 / 1.025 = 975.61
    real = adjust_for_inflation(1000, 0.025, 1)
    assert abs(real - 975.61) < 0.10


def test_inflation_negative_value():
    # Negative NSV should still adjust correctly
    real = adjust_for_inflation(-50000, 0.03, 5)
    expected = -50000 / (1.03 ** 5)
    assert abs(real - expected) < 0.10
