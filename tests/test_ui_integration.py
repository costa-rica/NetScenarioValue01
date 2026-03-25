"""
Phase 3 integration tests — end-to-end API flow that the frontend depends on.
No real browser required; tests the full save → list → load → clone → delete lifecycle.
"""
import copy
from tests.conftest import VALID_SCENARIO


def test_calculate_then_save_then_list(client):
    """Full flow: calculate, save, verify in list."""
    calc_resp = client.post("/api/calculate", json=VALID_SCENARIO)
    assert calc_resp.status_code == 200

    save_resp = client.post("/api/scenarios", json=VALID_SCENARIO)
    assert save_resp.status_code == 201
    saved_id = save_resp.get_json()["id"]

    list_resp = client.get("/api/scenarios")
    ids = [s["id"] for s in list_resp.get_json()]
    assert saved_id in ids


def test_load_saved_scenario(client):
    """Save a scenario, then load it by ID and verify fields round-trip."""
    save_resp = client.post("/api/scenarios", json=VALID_SCENARIO)
    saved_id = save_resp.get_json()["id"]

    load_resp = client.get(f"/api/scenarios/{saved_id}")
    assert load_resp.status_code == 200
    loaded = load_resp.get_json()
    assert loaded["name"] == VALID_SCENARIO["name"]
    assert loaded["global_inputs"]["analysis_horizon_years"] == 10


def test_clone_scenario(client):
    """Clone by loading, changing the name, and saving as a new scenario."""
    orig = client.post("/api/scenarios", json=VALID_SCENARIO).get_json()
    orig_id = orig["id"]

    # Load the original
    loaded = client.get(f"/api/scenarios/{orig_id}").get_json()

    # Simulate clone: change name, strip id, re-save
    cloned = copy.deepcopy(loaded)
    cloned["name"] = f"Copy of {loaded['name']}"
    cloned.pop("id", None)

    clone_resp = client.post("/api/scenarios", json=cloned)
    assert clone_resp.status_code == 201
    clone_id = clone_resp.get_json()["id"]
    assert clone_id != orig_id

    # Both should appear in list
    all_scenarios = client.get("/api/scenarios").get_json()
    assert len(all_scenarios) == 2


def test_delete_original_clone_remains(client):
    """Delete the original; the clone should still exist."""
    orig = client.post("/api/scenarios", json=VALID_SCENARIO).get_json()
    orig_id = orig["id"]

    cloned_payload = copy.deepcopy(VALID_SCENARIO)
    cloned_payload["name"] = "Clone"
    clone = client.post("/api/scenarios", json=cloned_payload).get_json()
    clone_id = clone["id"]

    del_resp = client.delete(f"/api/scenarios/{orig_id}")
    assert del_resp.status_code == 200

    remaining = client.get("/api/scenarios").get_json()
    ids = [s["id"] for s in remaining]
    assert orig_id not in ids
    assert clone_id in ids


def test_compare_multiple_saved_scenarios(client):
    """Save two scenarios and compare them; verify the best is marked."""
    s1 = copy.deepcopy(VALID_SCENARIO)
    s1["name"] = "No Prepay"
    s2 = copy.deepcopy(VALID_SCENARIO)
    s2["name"] = "Heavy Prepay"
    s2["first_home"]["mortgage"]["additional_monthly_prepayment"] = 1000

    saved1 = client.post("/api/scenarios", json=s1).get_json()
    saved2 = client.post("/api/scenarios", json=s2).get_json()

    # Load both payloads as the frontend would, then compare
    p1 = client.get(f"/api/scenarios/{saved1['id']}").get_json()
    p2 = client.get(f"/api/scenarios/{saved2['id']}").get_json()

    compare_resp = client.post("/api/compare", json=[p1, p2])
    assert compare_resp.status_code == 200
    results = compare_resp.get_json()

    assert len(results) == 2
    best = [r for r in results if r.get("is_best")]
    assert len(best) == 1


def test_second_home_scenario_full_flow(client):
    """Calculate, save, and reload a second-home scenario."""
    payload = copy.deepcopy(VALID_SCENARIO)
    payload["name"] = "Buy Second Home"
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

    calc_resp = client.post("/api/calculate", json=payload)
    assert calc_resp.status_code == 200
    result = calc_resp.get_json()
    assert result["summary"]["second_home_equity"] > 0
    assert result["summary"]["preference_value"] == 25000

    save_resp = client.post("/api/scenarios", json=payload)
    assert save_resp.status_code == 201
    saved_id = save_resp.get_json()["id"]

    loaded = client.get(f"/api/scenarios/{saved_id}").get_json()
    assert loaded["include_second_home"] is True
    assert loaded["second_home_extras"]["preference_value"] == 25000
