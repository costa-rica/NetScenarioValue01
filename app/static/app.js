'use strict';

// ─────────────────────────────────────────────
// Formatting helpers
// ─────────────────────────────────────────────

function formatCurrency(value) {
  if (value === null || value === undefined) return '—';
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(value);
}

function formatMonths(months) {
  if (months === null || months === undefined) return 'Not within horizon';
  const yrs = Math.floor(months / 12);
  const mo = months % 12;
  if (yrs === 0) return `${mo} mo`;
  if (mo === 0) return `${yrs} yr`;
  return `${yrs} yr ${mo} mo`;
}

// ─────────────────────────────────────────────
// Form → API payload
// ─────────────────────────────────────────────

function val(id) {
  return document.getElementById(id).value.trim();
}

function numVal(id) {
  const v = parseFloat(document.getElementById(id).value);
  return isNaN(v) ? null : v;
}

function rateVal(id) {
  const v = numVal(id);
  return v === null ? null : v / 100;
}

function getFormData() {
  const includeSecondHome = document.getElementById('include-second-home').checked;
  const displayMode = document.querySelector('input[name="display-mode"]:checked').value;
  const sp500Return = rateVal('sp500-return');

  // Investment return: use override if provided, else fall back to global SP500
  const invReturnOverride = rateVal('inv-return-rate');
  const invReturn = invReturnOverride !== null ? invReturnOverride : sp500Return;

  const payload = {
    name: val('scenario-name') || 'Unnamed Scenario',
    global_inputs: {
      analysis_horizon_years: numVal('horizon-years'),
      annual_inflation_rate: rateVal('inflation-rate'),
      annual_sp500_return: sp500Return,
      display_mode: displayMode,
    },
    first_home: {
      current_value: numVal('fh-current-value'),
      annual_appreciation_rate: rateVal('fh-appreciation'),
      mortgage: {
        principal_balance: numVal('fh-principal'),
        annual_interest_rate: rateVal('fh-rate'),
        required_monthly_payment: numVal('fh-payment'),
        additional_monthly_prepayment: numVal('fh-prepayment') ?? 0,
        remaining_term_months: numVal('fh-term'),
      },
    },
    investment: {
      initial_balance: numVal('inv-initial'),
      monthly_contribution: numVal('inv-contribution'),
      annual_return_rate: invReturn,
      contribution_timing: document.getElementById('inv-timing').value,
    },
    include_second_home: includeSecondHome,
  };

  if (includeSecondHome) {
    payload.second_home = {
      current_value: numVal('sh-current-value'),
      annual_appreciation_rate: rateVal('sh-appreciation'),
      mortgage: {
        principal_balance: numVal('sh-principal'),
        annual_interest_rate: rateVal('sh-rate'),
        required_monthly_payment: numVal('sh-payment'),
        additional_monthly_prepayment: numVal('sh-prepayment') ?? 0,
        remaining_term_months: numVal('sh-term'),
      },
    };
    payload.second_home_extras = {
      annual_net_rental_cash_flow: numVal('sh-rental-income') ?? 0,
      annual_insurance: numVal('sh-insurance') ?? 0,
      annual_taxes: numVal('sh-taxes') ?? 0,
      annual_maintenance: numVal('sh-maintenance') ?? 0,
      annual_hoa: numVal('sh-hoa') ?? 0,
      preference_value: numVal('sh-preference-value') ?? 0,
    };
  }

  return payload;
}

// ─────────────────────────────────────────────
// Form ← saved scenario payload
// ─────────────────────────────────────────────

function populateForm(s) {
  const g = s.global_inputs;
  document.getElementById('scenario-name').value = s.name || '';
  document.getElementById('horizon-years').value = g.analysis_horizon_years;
  document.getElementById('inflation-rate').value = +(g.annual_inflation_rate * 100).toFixed(4);
  document.getElementById('sp500-return').value = +(g.annual_sp500_return * 100).toFixed(4);
  document.querySelector(`input[name="display-mode"][value="${g.display_mode}"]`).checked = true;

  const fh = s.first_home;
  document.getElementById('fh-current-value').value = fh.current_value;
  document.getElementById('fh-appreciation').value = +(fh.annual_appreciation_rate * 100).toFixed(4);
  document.getElementById('fh-principal').value = fh.mortgage.principal_balance;
  document.getElementById('fh-rate').value = +(fh.mortgage.annual_interest_rate * 100).toFixed(4);
  document.getElementById('fh-payment').value = fh.mortgage.required_monthly_payment;
  document.getElementById('fh-prepayment').value = fh.mortgage.additional_monthly_prepayment ?? 0;
  document.getElementById('fh-term').value = fh.mortgage.remaining_term_months ?? '';

  const inv = s.investment;
  document.getElementById('inv-initial').value = inv.initial_balance;
  document.getElementById('inv-contribution').value = inv.monthly_contribution;
  document.getElementById('inv-timing').value = inv.contribution_timing;
  // Only show override if it differs from global SP500
  const invRate = inv.annual_return_rate;
  const globalRate = g.annual_sp500_return;
  document.getElementById('inv-return-rate').value =
    invRate !== null && Math.abs(invRate - globalRate) > 0.0001
      ? +(invRate * 100).toFixed(4)
      : '';

  const includeSecondHome = !!s.include_second_home;
  document.getElementById('include-second-home').checked = includeSecondHome;
  document.getElementById('second-home-fields').hidden = !includeSecondHome;

  if (includeSecondHome && s.second_home) {
    const sh = s.second_home;
    document.getElementById('sh-current-value').value = sh.current_value ?? '';
    document.getElementById('sh-appreciation').value = sh.annual_appreciation_rate != null
      ? +(sh.annual_appreciation_rate * 100).toFixed(4) : '';
    document.getElementById('sh-principal').value = sh.mortgage?.principal_balance ?? '';
    document.getElementById('sh-rate').value = sh.mortgage?.annual_interest_rate != null
      ? +(sh.mortgage.annual_interest_rate * 100).toFixed(4) : '';
    document.getElementById('sh-payment').value = sh.mortgage?.required_monthly_payment ?? '';
    document.getElementById('sh-prepayment').value = sh.mortgage?.additional_monthly_prepayment ?? 0;
    document.getElementById('sh-term').value = sh.mortgage?.remaining_term_months ?? '';

    const ex = s.second_home_extras || {};
    document.getElementById('sh-rental-income').value = ex.annual_net_rental_cash_flow ?? 0;
    document.getElementById('sh-insurance').value = ex.annual_insurance ?? 0;
    document.getElementById('sh-taxes').value = ex.annual_taxes ?? 0;
    document.getElementById('sh-maintenance').value = ex.annual_maintenance ?? 0;
    document.getElementById('sh-hoa').value = ex.annual_hoa ?? 0;
    document.getElementById('sh-preference-value').value = ex.preference_value ?? 0;
  }
}

function clearForm() {
  document.getElementById('scenario-form').reset();
  document.getElementById('second-home-fields').hidden = true;
  document.getElementById('form-errors').hidden = true;
  hideResults();
}

// ─────────────────────────────────────────────
// Results display
// ─────────────────────────────────────────────

function showResults(data) {
  const { summary, supporting, scenario_name, display_mode } = data;

  document.getElementById('results-placeholder').hidden = true;
  document.getElementById('results-content').hidden = false;

  document.getElementById('results-scenario-name').textContent = scenario_name;
  document.getElementById('results-nsv').textContent = formatCurrency(summary.net_scenario_value);

  const realEl = document.getElementById('results-real-nsv');
  if (summary.real_net_scenario_value !== null) {
    realEl.textContent = `${formatCurrency(summary.real_net_scenario_value)} real (inflation-adjusted)`;
  } else {
    realEl.textContent = '';
  }

  document.getElementById('m-investment-fv').textContent = formatCurrency(summary.investment_future_value);
  document.getElementById('m-fh-equity').textContent = formatCurrency(summary.first_home_equity);
  document.getElementById('m-fh-payments').textContent = formatCurrency(summary.first_home_total_payment);

  const hasSecondHome = summary.second_home_total_payment > 0 || summary.second_home_equity > 0;
  setCardVisible('card-sh-equity', hasSecondHome, 'm-sh-equity', formatCurrency(summary.second_home_equity));
  setCardVisible('card-sh-payments', hasSecondHome, 'm-sh-payments', formatCurrency(summary.second_home_total_payment));
  setCardVisible('card-sh-cashflow', hasSecondHome, 'm-sh-cashflow', formatCurrency(summary.net_second_home_cash_flow));
  setCardVisible('card-preference', summary.preference_value > 0, 'm-preference', formatCurrency(summary.preference_value));

  // Supporting
  document.getElementById('s-fh-interest').textContent = formatCurrency(supporting.first_home_total_interest);
  document.getElementById('s-fh-balance').textContent = formatCurrency(supporting.first_home_remaining_balance);
  document.getElementById('s-fh-payoff').textContent = formatMonths(supporting.first_home_months_to_payoff);
  document.getElementById('s-fh-propval').textContent = '—'; // not returned separately, would need additional endpoint

  setRowVisible('row-sh-interest', hasSecondHome, 's-sh-interest', formatCurrency(supporting.second_home_total_interest));
  setRowVisible('row-sh-balance', hasSecondHome, 's-sh-balance', formatCurrency(supporting.second_home_remaining_balance));
  setRowVisible('row-sh-payoff', hasSecondHome, 's-sh-payoff', formatMonths(supporting.second_home_months_to_payoff));
  setRowVisible('row-sh-propval', hasSecondHome, 's-sh-propval', '—');

  document.getElementById('s-inv-contributions').textContent = formatCurrency(supporting.total_invested_contributions);
  document.getElementById('s-total-payments').textContent = formatCurrency(supporting.total_mortgage_payments);
}

function setCardVisible(cardId, visible, valueId, formatted) {
  const card = document.getElementById(cardId);
  card.hidden = !visible;
  if (visible) document.getElementById(valueId).textContent = formatted;
}

function setRowVisible(rowId, visible, valueId, formatted) {
  const row = document.getElementById(rowId);
  row.hidden = !visible;
  if (visible) document.getElementById(valueId).textContent = formatted;
}

function hideResults() {
  document.getElementById('results-placeholder').hidden = false;
  document.getElementById('results-content').hidden = true;
}

// ─────────────────────────────────────────────
// API calls
// ─────────────────────────────────────────────

async function apiCalculate(payload) {
  const resp = await fetch('/api/calculate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  return { ok: resp.ok, data: await resp.json() };
}

async function apiSaveScenario(payload) {
  const resp = await fetch('/api/scenarios', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  return { ok: resp.ok, data: await resp.json() };
}

async function apiListScenarios() {
  const resp = await fetch('/api/scenarios');
  return resp.json();
}

async function apiGetScenario(id) {
  const resp = await fetch(`/api/scenarios/${id}`);
  return resp.json();
}

async function apiDeleteScenario(id) {
  const resp = await fetch(`/api/scenarios/${id}`, { method: 'DELETE' });
  return resp.ok;
}

async function apiCompare(payloads) {
  const resp = await fetch('/api/compare', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payloads),
  });
  return { ok: resp.ok, data: await resp.json() };
}

// ─────────────────────────────────────────────
// Error display
// ─────────────────────────────────────────────

function showErrors(errors) {
  const banner = document.getElementById('form-errors');
  banner.hidden = false;
  if (Array.isArray(errors) && errors.length > 1) {
    banner.innerHTML = '<ul>' + errors.map(e => `<li>${e}</li>`).join('') + '</ul>';
  } else {
    banner.textContent = Array.isArray(errors) ? errors[0] : String(errors);
  }
  banner.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function clearErrors() {
  const banner = document.getElementById('form-errors');
  banner.hidden = true;
  banner.innerHTML = '';
}

// ─────────────────────────────────────────────
// Saved scenario list
// ─────────────────────────────────────────────

async function refreshScenarioList() {
  const scenarios = await apiListScenarios();
  const list = document.getElementById('scenario-list');
  const empty = document.getElementById('saved-empty');
  const compareBtn = document.getElementById('btn-compare');

  if (scenarios.length === 0) {
    empty.hidden = false;
    list.innerHTML = '';
    compareBtn.disabled = true;
    return;
  }

  empty.hidden = true;
  list.innerHTML = '';

  scenarios.forEach(s => {
    const item = document.createElement('div');
    item.className = 'scenario-item';
    item.dataset.id = s.id;

    item.innerHTML = `
      <input type="checkbox" class="compare-check" data-id="${s.id}" title="Select for comparison" />
      <span class="scenario-item-name">${escapeHtml(s.name || 'Unnamed')}</span>
      <div class="scenario-item-actions">
        <button class="btn btn-secondary btn-load" data-id="${s.id}">Load</button>
        <button class="btn btn-ghost btn-clone" data-id="${s.id}">Clone</button>
        <button class="btn btn-danger btn-delete" data-id="${s.id}">Delete</button>
      </div>
    `;
    list.appendChild(item);
  });

  // Update compare button state based on checkboxes
  updateCompareButton();
}

function updateCompareButton() {
  const checked = document.querySelectorAll('.compare-check:checked');
  document.getElementById('btn-compare').disabled = checked.length < 2;
}

// ─────────────────────────────────────────────
// Comparison table
// ─────────────────────────────────────────────

function showComparison(results) {
  const tbody = document.getElementById('comparison-tbody');
  tbody.innerHTML = '';

  results.forEach(r => {
    const s = r.summary;
    const totalEquity = (s.first_home_equity || 0) + (s.second_home_equity || 0);
    const totalPayments = (s.first_home_total_payment || 0) + (s.second_home_total_payment || 0);
    const isBest = r.is_best;

    const tr = document.createElement('tr');
    if (isBest) tr.className = 'best-row';
    tr.innerHTML = `
      <td>${escapeHtml(r.scenario_name)}${isBest ? '<span class="best-badge">Best</span>' : ''}</td>
      <td>${formatCurrency(s.net_scenario_value)}</td>
      <td>${formatCurrency(s.investment_future_value)}</td>
      <td>${formatCurrency(totalPayments)}</td>
      <td>${formatCurrency(totalEquity)}</td>
      <td>${formatCurrency(s.preference_value)}</td>
      <td>${s.real_net_scenario_value !== null ? formatCurrency(s.real_net_scenario_value) : '—'}</td>
    `;
    tbody.appendChild(tr);
  });

  document.getElementById('section-comparison').hidden = false;
  document.getElementById('section-comparison').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ─────────────────────────────────────────────
// Utility
// ─────────────────────────────────────────────

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

// ─────────────────────────────────────────────
// Event listeners
// ─────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {

  // Toggle second home section
  document.getElementById('include-second-home').addEventListener('change', e => {
    document.getElementById('second-home-fields').hidden = !e.target.checked;
  });

  // Calculate
  document.getElementById('btn-calculate').addEventListener('click', async () => {
    clearErrors();
    const payload = getFormData();
    const { ok, data } = await apiCalculate(payload);
    if (!ok) {
      showErrors(data.errors || ['An error occurred. Please check your inputs.']);
    } else {
      showResults(data);
    }
  });

  // Save scenario
  document.getElementById('btn-save').addEventListener('click', async () => {
    clearErrors();
    const payload = getFormData();
    const { ok, data } = await apiSaveScenario(payload);
    if (!ok) {
      showErrors(data.errors || ['Failed to save scenario.']);
    } else {
      await refreshScenarioList();
    }
  });

  // Clear form
  document.getElementById('btn-clear').addEventListener('click', () => {
    clearForm();
  });

  // Load / Clone / Delete (event delegation on scenario list)
  document.getElementById('scenario-list').addEventListener('click', async e => {
    const loadBtn = e.target.closest('.btn-load');
    const cloneBtn = e.target.closest('.btn-clone');
    const deleteBtn = e.target.closest('.btn-delete');

    if (loadBtn) {
      const id = loadBtn.dataset.id;
      const scenario = await apiGetScenario(id);
      populateForm(scenario);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    if (cloneBtn) {
      const id = cloneBtn.dataset.id;
      const scenario = await apiGetScenario(id);
      scenario.name = `Copy of ${scenario.name || 'Unnamed'}`;
      delete scenario.id;
      populateForm(scenario);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    if (deleteBtn) {
      const id = deleteBtn.dataset.id;
      const ok = await apiDeleteScenario(id);
      if (ok) await refreshScenarioList();
    }
  });

  // Compare checkbox change
  document.getElementById('scenario-list').addEventListener('change', e => {
    if (e.target.classList.contains('compare-check')) {
      updateCompareButton();
    }
  });

  // Compare selected
  document.getElementById('btn-compare').addEventListener('click', async () => {
    const checked = Array.from(document.querySelectorAll('.compare-check:checked'));
    if (checked.length < 2) return;

    const payloads = await Promise.all(checked.map(cb => apiGetScenario(cb.dataset.id)));
    const { ok, data } = await apiCompare(payloads);
    if (!ok) {
      showErrors(data.errors || ['Comparison failed.']);
    } else {
      showComparison(data);
    }
  });

  // Close comparison
  document.getElementById('btn-close-comparison').addEventListener('click', () => {
    document.getElementById('section-comparison').hidden = true;
  });

  // Initial load of saved scenarios
  refreshScenarioList();
});
