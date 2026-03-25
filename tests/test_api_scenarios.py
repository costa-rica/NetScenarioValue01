import copy
import pytest
from tests.conftest import VALID_SCENARIO


def test_list_scenarios_empty(client):
    resp = client.get("/api/scenarios")
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_save_scenario_returns_201(client):
    resp = client.post("/api/scenarios", json=VALID_SCENARIO)
    assert resp.status_code == 201


def test_save_scenario_returns_id(client):
    resp = client.post("/api/scenarios", json=VALID_SCENARIO)
    data = resp.get_json()
    assert "id" in data


def test_save_and_list(client):
    client.post("/api/scenarios", json=VALID_SCENARIO)
    resp = client.get("/api/scenarios")
    scenarios = resp.get_json()
    assert len(scenarios) == 1
    assert scenarios[0]["name"] == "Test Scenario"


def test_save_multiple_and_list(client):
    s2 = copy.deepcopy(VALID_SCENARIO)
    s2["name"] = "Scenario B"
    client.post("/api/scenarios", json=VALID_SCENARIO)
    client.post("/api/scenarios", json=s2)
    resp = client.get("/api/scenarios")
    assert len(resp.get_json()) == 2


def test_get_scenario_by_id(client):
    saved = client.post("/api/scenarios", json=VALID_SCENARIO).get_json()
    scenario_id = saved["id"]
    resp = client.get(f"/api/scenarios/{scenario_id}")
    assert resp.status_code == 200
    assert resp.get_json()["id"] == scenario_id


def test_get_nonexistent_scenario_returns_404(client):
    resp = client.get("/api/scenarios/does-not-exist")
    assert resp.status_code == 404


def test_delete_scenario(client):
    saved = client.post("/api/scenarios", json=VALID_SCENARIO).get_json()
    scenario_id = saved["id"]
    resp = client.delete(f"/api/scenarios/{scenario_id}")
    assert resp.status_code == 200
    assert resp.get_json()["deleted"] == scenario_id


def test_delete_removes_from_list(client):
    saved = client.post("/api/scenarios", json=VALID_SCENARIO).get_json()
    scenario_id = saved["id"]
    client.delete(f"/api/scenarios/{scenario_id}")
    resp = client.get("/api/scenarios")
    assert resp.get_json() == []


def test_delete_nonexistent_returns_404(client):
    resp = client.delete("/api/scenarios/does-not-exist")
    assert resp.status_code == 404


def test_save_invalid_scenario_returns_400(client):
    bad = copy.deepcopy(VALID_SCENARIO)
    bad["global_inputs"]["analysis_horizon_years"] = 0
    resp = client.post("/api/scenarios", json=bad)
    assert resp.status_code == 400
    assert "errors" in resp.get_json()
