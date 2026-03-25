# Net Scenario Value

## Project Overview

A locally-run web app for comparing housing and investment strategies by calculating a Net Scenario Value (NSV) for each scenario. Built with Python (Flask) for the backend and vanilla HTML/CSS/JS for the frontend, with scenario data persisted to a local JSON file.

## Setup

1. Create a virtual environment: `python3 -m venv venv`
2. Activate it: `source venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`

## Usage

Start the server:

```
python run.py
```

Open `http://localhost:5000` in a browser.

To run tests:

```
python -m pytest tests/ -v
```

## Project Structure

```
NetScenarioValue01/
├── app/
│   ├── calc/
│   │   ├── amortization.py   # Month-by-month mortgage amortization
│   │   ├── investment.py     # Investment future value calculations
│   │   ├── nsv.py            # Net Scenario Value formula and orchestration
│   │   ├── property.py       # Property value projection and equity
│   │   └── validation.py     # Input validation rules
│   ├── models/
│   │   └── models.py         # Dataclasses: Mortgage, Property, Investment, Scenario
│   ├── static/
│   │   ├── index.html        # Single-page frontend
│   │   ├── style.css         # Styles
│   │   └── app.js            # Frontend logic
│   ├── api.py                # Flask routes
│   ├── serializers.py        # JSON dict ↔ dataclass conversion
│   └── storage.py            # Read/write scenarios to data/scenarios.json
├── data/
│   └── scenarios.json        # Saved scenarios (auto-created, git-ignored)
├── tests/                    # pytest test suite (105 tests)
├── docs/
│   ├── net_scenario_value_specification.md
│   └── requirements/
│       └── TODO.md
├── run.py                    # App entry point
└── requirements.txt
```

## .env

This project does not use environment variables. Configuration is handled directly in `run.py` (port, debug mode).

## References

- [Net Scenario Value Specification](docs/net_scenario_value_specification.md)
- [Build TODO](docs/requirements/completed/TODO.md)
