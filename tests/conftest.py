import pytest
import tempfile
import os
import app.storage as storage
from app.api import create_app


VALID_SCENARIO = {
    "name": "Test Scenario",
    "global_inputs": {
        "analysis_horizon_years": 10,
        "annual_inflation_rate": 0.025,
        "annual_sp500_return": 0.08,
        "display_mode": "nominal",
    },
    "first_home": {
        "current_value": 350000,
        "annual_appreciation_rate": 0.03,
        "mortgage": {
            "principal_balance": 224000,
            "annual_interest_rate": 0.035,
            "required_monthly_payment": 1400,
            "additional_monthly_prepayment": 0,
        },
    },
    "investment": {
        "initial_balance": 50000,
        "monthly_contribution": 1500,
        "annual_return_rate": 0.08,
        "contribution_timing": "end_of_month",
    },
    "include_second_home": False,
}


@pytest.fixture
def client(tmp_path):
    """Flask test client with isolated temporary data file."""
    tmp_data = str(tmp_path / "scenarios.json")
    storage.DATA_FILE = tmp_data
    app = create_app()
    app.config["TESTING"] = True
    # Phase 3 needs a real index.html; create a stub so / doesn't 404 in API tests
    with open(os.path.join(app.static_folder, "index.html"), "w") as f:
        f.write("<html><body>stub</body></html>")
    with app.test_client() as c:
        yield c
