# Net Scenario Value Model Specification

## 1. Purpose

This specification defines a financial model for calculating a user's Net Scenario Value across multiple housing and investment scenarios.

The application should allow a user to enter financial assumptions and compare scenarios such as:

1. Continue current mortgage payoff strategy and invest remaining cash in an S&P 500 fund
2. Increase or decrease mortgage prepayment on the first home
3. Purchase a second property
4. Choose not to purchase a second property

The goal is to produce a single comparable value for each scenario called Net Scenario Value.

## 2. Conceptual Definition

Net Scenario Value represents the user's estimated net financial outcome over a chosen analysis horizon.

A general form is:

```text
Net Scenario Value = Investment Future Value
                   + Property Equity Value
                   - Loan Total Payments
                   + Optional Preference Value
```

Where:

1. Investment Future Value is the projected future value of invested funds
2. Property Equity Value is the estimated equity accumulated in owned properties
3. Loan Total Payments is the total amount paid across mortgages over the analysis period
4. Optional Preference Value is a user-defined value representing the non-financial personal value of owning a second home

## 3. Scope of Version 1

This version should be deterministic and scenario-based.

1. No Monte Carlo simulation
2. No tax modeling unless explicitly added later
3. No stochastic return model
4. No rental income model unless explicitly enabled as an extension
5. Inflation is included as an annual input and used to calculate real values if requested

## 4. User Inputs

### 4.1 Global Inputs

These apply to every scenario unless overridden.

1. Analysis horizon in years
2. Annual inflation rate
3. Annual S&P 500 expected return
4. Whether output should be shown in:
   1. nominal dollars
   2. real inflation-adjusted dollars

### 4.2 First Home Inputs

1. Current remaining principal balance
2. Mortgage annual interest rate
3. Required monthly payment
4. Additional monthly prepayment
5. Remaining term in months, if known
   1. If not known, the application may infer payoff duration from balance, rate, and payment
6. Current estimated property value
7. Estimated annual home appreciation rate

### 4.3 Second Home Inputs

1. Include second home in scenario: yes or no
2. Loan principal for second home
3. Mortgage annual interest rate
4. Required monthly payment
5. Additional monthly prepayment
6. Loan term in months
7. Current purchase price or starting property value
8. Estimated annual appreciation rate
9. Optional annual net rental cash flow
10. Optional annual ownership costs not embedded in mortgage:
    1. insurance
    2. taxes
    3. maintenance
    4. HOA
11. Optional preference value of owning the second home

### 4.4 Investment Inputs

1. Initial invested balance
2. Monthly contribution amount
3. Contribution timing:
   1. end of month
   2. beginning of month
4. Annual expected return
   1. default to global S&P 500 expected return unless scenario overrides it

## 5. Scenario Definition

A scenario is a complete set of assumptions describing how the user allocates available money.

Each scenario should contain:

1. Scenario name
2. First home payment strategy
3. Investment contribution strategy
4. Whether a second home is purchased
5. If second home is included, all second home assumptions
6. Whether preference value is included
7. Whether results are shown in nominal or real terms

Example scenarios:

1. Pay extra on first home and invest the rest
2. Stop extra prepayment and maximize investing
3. Buy second home and reduce stock investing
4. Buy second home and stop first-home prepayment

## 6. Core Calculations

### 6.1 Mortgage Total Payment

For each mortgage, calculate:

1. Total Payment over the analysis horizon
2. Remaining balance at the horizon
3. Interest paid over the horizon
4. Principal paid over the horizon

For each month:

1. Monthly interest rate = annual rate / 12
2. Interest for month = prior balance × monthly interest rate
3. Principal payment = total monthly payment - interest
4. New balance = prior balance - principal payment

Where:

```text
Total monthly payment = required monthly payment + additional monthly prepayment
```

Stop when either:

1. balance reaches zero, or
2. the analysis horizon ends

Then define:

```text
Mortgage Total Payment = sum of all monthly payments made during the analysis horizon
```

### 6.2 Property Value Projection

For each property:

```text
Future Property Value = Current Property Value × (1 + annual appreciation rate) ^ years
```

If monthly compounding is preferred:

```text
Future Property Value = Current Property Value × (1 + annual appreciation rate / 12) ^ total_months
```

### 6.3 Property Equity at Horizon

For each property:

```text
Property Equity = Future Property Value - Remaining Mortgage Balance
```

### 6.4 Investment Future Value

For the S&P 500 investment account:

```text
Future Value = Future value of initial balance + future value of monthly contributions
```

Using monthly compounding:

1. Monthly investment return = annual return / 12
2. Number of periods = analysis horizon in months

If contributions occur at end of month:

```text
FV_initial = Initial Balance × (1 + r)^n
FV_contributions = Monthly Contribution × [((1 + r)^n - 1) / r]
Investment Future Value = FV_initial + FV_contributions
```

Where:

1. `r` = monthly investment return
2. `n` = number of months

If `r = 0`, then:

```text
Investment Future Value = Initial Balance + (Monthly Contribution × n)
```

### 6.5 Additional Cash Flows from Second Home

If enabled, include annual non-mortgage costs and annual net rental cash flow.

Convert annual values to monthly values if using monthly modeling.

Define:

```text
Net Second Home Cash Flow = total rental inflows - total non-mortgage ownership costs
```

This may be positive or negative over the analysis horizon.

### 6.6 Preference Value

Preference Value is a user-entered number representing the personal value of owning the second home.

This can be modeled in one of two ways:

1. Lump sum value added once at the horizon
2. Annual value accumulated over the horizon

Version 1 recommendation:

```text
Preference Value = user-entered lump sum
```

This keeps implementation simple and makes it easy for users to test what emotional or lifestyle value would justify the second home.

## 7. Net Scenario Value Formula

For a scenario with one or two properties:

```text
Net Scenario Value = Investment Future Value
                   + Equity in First Home
                   + Equity in Second Home
                   - Total Payment on First Home
                   - Total Payment on Second Home
                   + Net Second Home Cash Flow
                   + Preference Value
```

If there is no second home, then second-home terms are zero.

## 8. Inflation Adjustment

The application should support both nominal and real results.

### 8.1 Nominal Output

Nominal output uses raw future dollar values.

### 8.2 Real Output

Real output inflation-adjusts the final values into present-dollar terms.

Use:

```text
Real Value = Nominal Value / (1 + annual inflation rate) ^ years
```

This should be applied consistently to final outputs if the user selects real terms.

Recommended behavior:

1. Compute everything in nominal terms first
2. Convert final summary outputs into real terms

## 9. Output Requirements

For each scenario, the application should display:

### 9.1 Summary Metrics

1. Net Scenario Value
2. Investment Future Value
3. First Home Total Payment
4. First Home Equity at Horizon
5. Second Home Total Payment, if applicable
6. Second Home Equity at Horizon, if applicable
7. Net Second Home Cash Flow, if applicable
8. Preference Value used
9. Inflation-adjusted Net Scenario Value, if enabled

### 9.2 Supporting Metrics

1. Total interest paid for each mortgage
2. Remaining mortgage balance at horizon
3. Property value at horizon
4. Total invested contributions
5. Total mortgage payments made
6. Number of months until first mortgage payoff
7. Number of months until second mortgage payoff

### 9.3 Comparison View

The application should support side-by-side comparison of scenarios.

Recommended table columns:

1. Scenario name
2. Net Scenario Value
3. Investment Future Value
4. Total Loan Payments
5. Total Equity
6. Preference Value
7. Real Net Scenario Value

## 10. Interpretation Guidance for Users

The application should include explanatory text such as:

1. Higher Net Scenario Value indicates a better overall financial outcome under the selected assumptions
2. This is not a guaranteed forecast
3. The result depends strongly on assumed investment returns, appreciation, inflation, and payment behavior
4. Preference Value reflects personal lifestyle value and is subjective
5. Users should compare multiple scenarios rather than relying on a single calculation

## 11. Recommended Data Model

A software engineer can represent the inputs using the following high-level structures.

### 11.1 Mortgage Object

```json
{
  "principal_balance": 224000,
  "annual_interest_rate": 0.035,
  "required_monthly_payment": 1400,
  "additional_monthly_prepayment": 1000,
  "remaining_term_months": 360
}
```

### 11.2 Property Object

```json
{
  "current_value": 350000,
  "annual_appreciation_rate": 0.03,
  "mortgage": {}
}
```

### 11.3 Investment Object

```json
{
  "initial_balance": 50000,
  "monthly_contribution": 1500,
  "annual_return_rate": 0.08,
  "contribution_timing": "end_of_month"
}
```

### 11.4 Scenario Object

```json
{
  "name": "Buy second home",
  "analysis_horizon_years": 30,
  "annual_inflation_rate": 0.025,
  "display_mode": "real",
  "first_home": {},
  "second_home": {},
  "investment": {},
  "include_second_home": true,
  "preference_value": 25000,
  "annual_net_second_home_cash_flow": 0
}
```

## 12. Validation Rules

The application should validate that:

1. Interest rates are between 0 and 1 if stored as decimals
2. Monthly payments are non-negative
3. Principal balances are non-negative
4. Analysis horizon is greater than zero
5. Inflation rate is reasonable and non-negative unless explicitly allowing deflation
6. Property values are non-negative
7. If second home is disabled, second-home fields are ignored
8. Additional monthly prepayment should not cause the final payment logic to overpay without adjustment

## 13. Calculation Order

Recommended calculation sequence:

1. Load scenario inputs
2. Generate amortization results for first-home mortgage
3. Generate amortization results for second-home mortgage if enabled
4. Project first-home property value
5. Project second-home property value if enabled
6. Calculate property equity values
7. Calculate investment future value
8. Sum second-home auxiliary cash flows
9. Apply Net Scenario Value formula
10. Convert to real dollars if requested
11. Return summary and supporting metrics

## 14. Version 2 Extensions

Possible future enhancements:

1. Taxes on investment gains
2. Mortgage interest tax deductions
3. Rental income and vacancy modeling
4. Maintenance inflation over time
5. Stochastic return simulations
6. Sensitivity analysis
7. Break-even Preference Value solver
8. Portfolio risk metrics
9. Opportunity-cost-based budget constraints

## 15. Suggested Engineering Notes

1. Use monthly time steps for mortgages and investments
2. Keep all rates stored as decimals, not percentages
3. Separate calculation logic from UI logic
4. Return both raw component values and final Net Scenario Value
5. Preserve intermediate results for charts and amortization tables
6. Support scenario cloning so users can modify one assumption at a time

## 16. Simple Example Formula Summary

For implementation, the final scenario calculation can be summarized as:

```text
NSV = FV_investments
    + (FV_home1 - remaining_loan_balance_home1)
    + (FV_home2 - remaining_loan_balance_home2)
    - total_payment_home1
    - total_payment_home2
    + net_cash_flow_home2
    + preference_value
```

Where absent components are set to zero.

## 17. Important Caveat

Net Scenario Value is a comparison metric for scenarios. It is not the same as profit, cash-on-cash return, or net worth. It is a decision-support value designed to compare alternative choices under the same assumptions.
