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
- [ ] Create `requirements.txt` (Flask, pytest, etc.)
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

### Phase 1 Tests

Run the following from the project root:

```bash
python -m pytest tests/ -v
```

Tests to verify:
1. `tests/test_amortization.py` — Mortgage amortization produces correct totals, handles early payoff, and prevents overpayment on the final payment.
2. `tests/test_investment.py` — Investment FV matches hand-calculated values for both end-of-month and beginning-of-month timing, and handles zero return.
3. `tests/test_property.py` — Property value projection and equity calculation return expected results.
4. `tests/test_nsv.py` — Full Net Scenario Value formula produces correct output for a reference scenario with known inputs and expected output.
5. `tests/test_validation.py` — Validation rejects invalid inputs (negative balances, rates > 1, zero horizon) and accepts valid inputs.
6. `tests/test_inflation.py` — Inflation adjustment converts nominal to real values correctly.

### Phase 1 Completion

> After all tasks above are complete, run `python -m pytest tests/ -v`.
> If any tests fail, fix the issues and re-run until all tests pass.
> Once all tests pass, check off all completed tasks in this file, then:
> ```bash
> git add -A
> git commit -m "Complete Phase 1: Project setup and calculation engine — see docs/requirements/TODO.md"
> ```

---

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
- [ ] Write API tests

### Phase 2 Tests

Run the following from the project root:

```bash
python -m pytest tests/ -v
```

Tests to verify (in addition to all Phase 1 tests still passing):
1. `tests/test_api_calculate.py` — `POST /api/calculate` returns correct summary and supporting metrics for a valid scenario, and returns 400 with error messages for invalid input.
2. `tests/test_api_scenarios.py` — CRUD operations work: save a scenario, list scenarios, load by ID, delete by ID. Verify responses and status codes.
3. `tests/test_api_compare.py` — `POST /api/compare` returns side-by-side results for multiple scenarios with correct structure.

### Phase 2 Completion

> After all tasks above are complete, run `python -m pytest tests/ -v`.
> If any tests fail, fix the issues and re-run until all tests pass.
> Once all tests pass, check off all completed tasks in this file, then:
> ```bash
> git add -A
> git commit -m "Complete Phase 2: Flask API and scenario persistence — see docs/requirements/TODO.md"
> ```

---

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

### Phase 3 Tests

Run the following from the project root:

```bash
python -m pytest tests/ -v
python -m pytest tests/test_ui_smoke.py -v
```

Tests to verify (in addition to all Phase 1 and Phase 2 tests still passing):
1. `tests/test_ui_smoke.py` — The Flask app serves the main page at `/` with status 200, the HTML contains all expected form sections (global inputs, first home, second home, investment, preference value), and the page includes the required interpretive guidance text.
2. `tests/test_ui_integration.py` — End-to-end flow: submit a scenario via the API, save it, load the scenarios list, verify saved scenario appears, clone it, delete the original, and confirm deletion. This validates that the API contracts the frontend depends on are intact.

Additionally, perform a manual smoke test:
1. Run `python run.py` and open `http://localhost:5000` in a browser.
2. Fill in sample values and click Calculate — verify results display.
3. Save, load, clone, and delete a scenario — verify each works.
4. Toggle the second home on/off — verify fields show/hide.
5. Switch between nominal and real output — verify values update.

### Phase 3 Completion

> After all tasks above are complete, run `python -m pytest tests/ -v`.
> If any tests fail, fix the issues and re-run until all tests pass.
> After automated tests pass, perform the manual smoke test described above.
> If any manual test fails, fix the issues and re-test.
> Once everything passes, check off all completed tasks in this file, then:
> ```bash
> git add -A
> git commit -m "Complete Phase 3: Frontend UI — see docs/requirements/TODO.md"
> ```

---

## Phase 4: Polish & Enhancements

Refinements after core functionality works.

- [ ] Add amortization schedule table view (month-by-month breakdown)
- [ ] Add basic charts (equity over time, investment growth, balance paydown) using a JS charting library
- [ ] Add responsive/mobile-friendly layout adjustments
- [ ] Add input presets or example scenarios for first-time users
- [ ] Add export comparison results to CSV or printable format
- [ ] Final UX review — field labels, tooltips, number formatting (currency, percentages)
- [ ] Write a short user-facing README with setup and usage instructions

### Phase 4 Tests

Run the following from the project root:

```bash
python -m pytest tests/ -v
```

Tests to verify (in addition to all prior phase tests still passing):
1. `tests/test_amortization_table.py` — The API returns a complete month-by-month amortization schedule with correct columns (month, payment, principal, interest, balance) and row count matching the payoff duration.
2. `tests/test_export.py` — The export endpoint returns valid CSV content with correct headers and data matching the comparison view.

Additionally, perform a manual review:
1. Run `python run.py` and open `http://localhost:5000` in a browser.
2. Verify amortization table displays correctly for a sample mortgage.
3. Verify charts render and update when a new calculation is run.
4. Resize the browser window — verify layout adapts for smaller screens.
5. Load an example preset scenario — verify fields populate correctly.
6. Export a comparison to CSV — verify the file downloads and opens correctly.
7. Review all field labels, tooltips, and number formatting for clarity and consistency.

### Phase 4 Completion

> After all tasks above are complete, run `python -m pytest tests/ -v`.
> If any tests fail, fix the issues and re-run until all tests pass.
> After automated tests pass, perform the manual review described above.
> If any issues are found, fix them and re-test.
> Once everything passes, check off all completed tasks in this file, then:
> ```bash
> git add -A
> git commit -m "Complete Phase 4: Polish and enhancements — see docs/requirements/TODO.md"
> ```
