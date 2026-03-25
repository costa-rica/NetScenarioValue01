import copy
import pytest
from tests.conftest import VALID_SCENARIO


def make_scenario(name, prepayment=0):
    s = copy.deepcopy(VALID_SCENARIO)
    s["name"] = name
    s["first_home"]["mortgage"]["additional_monthly_prepayment"] = prepayment
    return s


def test_compare_returns_200(client):
    payload = [make_scenario("A"), make_scenario("B", prepayment=500)]
    resp = client.post("/api/compare", json=payload)
    assert resp.status_code == 200


def test_compare_returns_list(client):
    payload = [make_scenario("A"), make_scenario("B")]
    resp = client.post("/api/compare", json=payload)
    data = resp.get_json()
    assert isinstance(data, list)
    assert len(data) == 2


def test_compare_result_has_required_columns(client):
    payload = [make_scenario("A"), make_scenario("B")]
    resp = client.post("/api/compare", json=payload)
    for item in resp.get_json():
        assert "scenario_name" in item
        assert "summary" in item
        summary = item["summary"]
        assert "net_scenario_value" in summary
        assert "investment_future_value" in summary
        assert "first_home_equity" in summary
        assert "first_home_total_payment" in summary
        assert "preference_value" in summary


def test_compare_marks_best_scenario(client):
    payload = [make_scenario("No Prepay", prepayment=0), make_scenario("Prepay", prepayment=500)]
    resp = client.post("/api/compare", json=payload)
    data = resp.get_json()
    best = [r for r in data if r.get("is_best")]
    assert len(best) == 1


def test_compare_single_scenario(client):
    resp = client.post("/api/compare", json=[make_scenario("Solo")])
    data = resp.get_json()
    assert len(data) == 1
    assert data[0]["is_best"] is True


def test_compare_invalid_body_returns_400(client):
    resp = client.post("/api/compare", json={"not": "a list"})
    assert resp.status_code == 400


def test_compare_invalid_scenario_in_list_returns_400(client):
    bad = copy.deepcopy(VALID_SCENARIO)
    bad["global_inputs"]["analysis_horizon_years"] = -1
    resp = client.post("/api/compare", json=[make_scenario("Good"), bad])
    assert resp.status_code == 400
    assert "errors" in resp.get_json()
