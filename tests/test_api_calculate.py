import copy
import pytest
from tests.conftest import VALID_SCENARIO


def test_calculate_returns_200(client):
    resp = client.post("/api/calculate", json=VALID_SCENARIO)
    assert resp.status_code == 200


def test_calculate_returns_summary_keys(client):
    resp = client.post("/api/calculate", json=VALID_SCENARIO)
    data = resp.get_json()
    assert "summary" in data
    assert "supporting" in data
    summary = data["summary"]
    for key in [
        "net_scenario_value",
        "investment_future_value",
        "first_home_total_payment",
        "first_home_equity",
        "first_home_future_value",
        "second_home_total_payment",
        "second_home_equity",
        "net_second_home_cash_flow",
        "preference_value",
    ]:
        assert key in summary, f"Missing key: {key}"


def test_calculate_returns_supporting_keys(client):
    resp = client.post("/api/calculate", json=VALID_SCENARIO)
    supporting = resp.get_json()["supporting"]
    for key in [
        "first_home_total_interest",
        "first_home_remaining_balance",
        "first_home_months_to_payoff",
        "total_invested_contributions",
        "total_mortgage_payments",
    ]:
        assert key in supporting, f"Missing key: {key}"


def test_calculate_nsv_is_numeric(client):
    resp = client.post("/api/calculate", json=VALID_SCENARIO)
    nsv = resp.get_json()["summary"]["net_scenario_value"]
    assert isinstance(nsv, (int, float))


def test_calculate_invalid_json_returns_400(client):
    resp = client.post("/api/calculate", data="not json", content_type="text/plain")
    assert resp.status_code == 400


def test_calculate_missing_field_returns_400(client):
    bad = copy.deepcopy(VALID_SCENARIO)
    del bad["first_home"]
    resp = client.post("/api/calculate", json=bad)
    assert resp.status_code == 400
    assert "errors" in resp.get_json()


def test_calculate_invalid_rate_returns_400(client):
    bad = copy.deepcopy(VALID_SCENARIO)
    bad["first_home"]["mortgage"]["annual_interest_rate"] = 5.0  # >1, invalid
    resp = client.post("/api/calculate", json=bad)
    assert resp.status_code == 400
    errors = resp.get_json()["errors"]
    assert any("annual_interest_rate" in e for e in errors)


def test_calculate_with_second_home(client):
    payload = copy.deepcopy(VALID_SCENARIO)
    payload["include_second_home"] = True
    payload["second_home"] = {
        "current_value": 250000,
        "annual_appreciation_rate": 0.03,
        "mortgage": {
            "principal_balance": 200000,
            "annual_interest_rate": 0.04,
            "required_monthly_payment": 1200,
            "additional_monthly_prepayment": 0,
        },
    }
    payload["second_home_extras"] = {
        "annual_net_rental_cash_flow": 6000,
        "annual_insurance": 1200,
        "annual_taxes": 3000,
        "annual_maintenance": 500,
        "annual_hoa": 0,
        "preference_value": 25000,
    }
    resp = client.post("/api/calculate", json=payload)
    assert resp.status_code == 200
    summary = resp.get_json()["summary"]
    assert summary["second_home_total_payment"] > 0
    assert summary["preference_value"] == 25000


def test_calculate_real_mode(client):
    payload = copy.deepcopy(VALID_SCENARIO)
    payload["global_inputs"]["display_mode"] = "real"
    resp = client.post("/api/calculate", json=payload)
    assert resp.status_code == 200
    summary = resp.get_json()["summary"]
    assert summary["real_net_scenario_value"] is not None
    assert summary["real_net_scenario_value"] < summary["net_scenario_value"]
