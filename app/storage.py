import json
import os
import uuid
from typing import List, Optional

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "scenarios.json")


def _load() -> dict:
    if not os.path.exists(DATA_FILE):
        return {"scenarios": {}}
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def _save(data: dict) -> None:
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def list_scenarios() -> List[dict]:
    data = _load()
    return list(data["scenarios"].values())


def get_scenario(scenario_id: str) -> Optional[dict]:
    data = _load()
    return data["scenarios"].get(scenario_id)


def save_scenario(scenario_payload: dict) -> dict:
    data = _load()
    scenario_id = str(uuid.uuid4())
    scenario_payload["id"] = scenario_id
    data["scenarios"][scenario_id] = scenario_payload
    _save(data)
    return scenario_payload


def delete_scenario(scenario_id: str) -> bool:
    data = _load()
    if scenario_id not in data["scenarios"]:
        return False
    del data["scenarios"][scenario_id]
    _save(data)
    return True
