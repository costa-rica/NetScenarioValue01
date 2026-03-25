# Net Scenario Value — Build TODO

## Technology Decisions

- **Backend:** Python with Flask (lightweight, easy to run locally)
- **Frontend:** Vanilla HTML/CSS/JS with a clean minimal design
- **Data persistence:** Local JSON file for saving/loading scenarios
- **Charts:** Deferred to Phase 4; V1 focuses on numeric output
- **Scenario cloning:** Included in Phase 3 (UI)

---

## Phase 1: Project Setup & Calculation Engine

Core logic with no UI — all math, models, and validation.

- [ ] Initialize Python project structure (`app/`, `app/models/`, `app/calc/`, `app/static/`, `app/templates/`)
- [ ] Create `requirements.txt` (Flask, etc.)
- [ ] Define data models: `Mortgage`, `Property`, `Investment`, `Scenario` (as Python dataclasses or classes)
- [ ] Implement mortgage amortization calculator (month-by-month)
  - [ ] Compute monthly interest, principal, and remaining balance
  - [ ] Handle early payoff (balance reaches zero before horizon)
  - [ ] Guard against overpayment on final payment
  - [ ] Return total payments, total interest, remaining balance, months to payoff
- [ ] Implement property value projection (annual or monthly compounding)
- [ ] Implement property equity calculation (future value minus remaining balance)
- [ ] Implement investment future value calculator
  - [ ] Handle end-of-month and beginning-of-month contribution timing
  - [ ] Handle zero-return edge case
- [ ] Implement net second-home cash flow aggregation (rental income minus ownership costs)
- [ ] Implement Net Scenario Value formula combining all components
- [ ] Implement inflation adjustment (nominal to real conversion)
- [ ] Implement input validation rules (rates 0–1, non-negative balances, horizon > 0, etc.)
- [ ] Write unit tests for all calculation functions
  - [ ] Amortization edge cases (zero rate, zero balance, large prepayment)
  - [ ] Investment FV with known hand-calculated values
  - [ ] Full NSV calculation with a reference scenario
  - [ ] Inflation adjustment correctness

## Phase 2: Flask API & Scenario Persistence

Wire the engine to HTTP endpoints and add save/load.

- [ ] Create Flask app entry point (`app/__init__.py` or `run.py`)
- [ ] Define API route: `POST /api/calculate` — accepts a scenario JSON, returns all summary and supporting metrics
- [ ] Define API route: `GET /api/scenarios` — list saved scenarios
- [ ] Define API route: `POST /api/scenarios` — save a scenario to local JSON file
- [ ] Define API route: `GET /api/scenarios/<id>` — load a single saved scenario
- [ ] Define API route: `DELETE /api/scenarios/<id>` — delete a saved scenario
- [ ] Define API route: `POST /api/compare` — accept multiple scenarios, return side-by-side comparison data
- [ ] Implement JSON file storage layer (read/write to `data/scenarios.json`)
- [ ] Add error handling and validation error responses (400 with messages)
- [ ] Test API endpoints manually or with pytest

## Phase 3: Frontend UI

Browser interface for inputting scenarios and viewing results.

- [ ] Create base HTML layout with clean, minimal CSS
- [ ] Build scenario input form
  - [ ] Global inputs section (horizon, inflation, S&P return, nominal/real toggle)
  - [ ] First home section (balance, rate, payments, prepayment, property value, appreciation)
  - [ ] Second home section (toggle to show/hide, all second-home fields including optional costs)
  - [ ] Investment section (initial balance, monthly contribution, timing, return override)
  - [ ] Preference value input
  - [ ] Scenario name field
- [ ] Add client-side form validation with user-friendly error messages
- [ ] Implement "Calculate" button — POST to `/api/calculate`, display results
- [ ] Build results display panel
  - [ ] Summary metrics (NSV, investment FV, equity, payments, cash flow, preference value)
  - [ ] Supporting metrics (interest paid, remaining balance, property value, contributions, payoff months)
  - [ ] Real vs nominal display based on user selection
- [ ] Build scenario comparison view
  - [ ] Side-by-side table with columns from spec section 9.3
  - [ ] Highlight the scenario with the highest NSV
- [ ] Implement save/load scenario controls
  - [ ] Save current inputs as a named scenario
  - [ ] Load a saved scenario into the form
  - [ ] Delete saved scenarios
- [ ] Implement scenario cloning (duplicate a saved scenario for modification)
- [ ] Add interpretive guidance text (spec section 10)

## Phase 4: Polish & Enhancements

Refinements after core functionality works.

- [ ] Add amortization schedule table view (month-by-month breakdown)
- [ ] Add basic charts (equity over time, investment growth, balance paydown) using a JS charting library
- [ ] Add responsive/mobile-friendly layout adjustments
- [ ] Add input presets or example scenarios for first-time users
- [ ] Add export comparison results to CSV or printable format
- [ ] Final UX review — field labels, tooltips, number formatting (currency, percentages)
- [ ] Write a short user-facing README with setup and usage instructions
