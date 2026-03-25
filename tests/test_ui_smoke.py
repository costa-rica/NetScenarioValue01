"""
Phase 3 smoke tests — verifies the frontend is served correctly and contains
all expected sections without requiring a real browser.
"""


def test_index_returns_200(client):
    resp = client.get("/")
    assert resp.status_code == 200


def test_index_content_type_is_html(client):
    resp = client.get("/")
    assert "text/html" in resp.content_type


def test_index_contains_global_section(client):
    html = client.get("/").data.decode()
    assert 'id="section-global"' in html


def test_index_contains_first_home_section(client):
    html = client.get("/").data.decode()
    assert 'id="section-first-home"' in html


def test_index_contains_second_home_section(client):
    html = client.get("/").data.decode()
    assert 'id="section-second-home"' in html


def test_index_contains_investment_section(client):
    html = client.get("/").data.decode()
    assert 'id="section-investment"' in html


def test_index_contains_scenario_name_field(client):
    html = client.get("/").data.decode()
    assert 'id="scenario-name"' in html


def test_index_contains_calculate_button(client):
    html = client.get("/").data.decode()
    assert 'id="btn-calculate"' in html


def test_index_contains_save_button(client):
    html = client.get("/").data.decode()
    assert 'id="btn-save"' in html


def test_index_contains_compare_button(client):
    html = client.get("/").data.decode()
    assert 'id="btn-compare"' in html


def test_index_contains_results_panel(client):
    html = client.get("/").data.decode()
    assert 'id="results-panel"' in html


def test_index_contains_saved_section(client):
    html = client.get("/").data.decode()
    assert 'id="section-saved"' in html


def test_index_contains_comparison_section(client):
    html = client.get("/").data.decode()
    assert 'id="section-comparison"' in html


def test_index_contains_guidance_section(client):
    html = client.get("/").data.decode()
    assert 'id="section-guidance"' in html


def test_index_contains_second_home_toggle(client):
    html = client.get("/").data.decode()
    assert 'id="include-second-home"' in html


def test_index_contains_display_mode_radios(client):
    html = client.get("/").data.decode()
    assert 'name="display-mode"' in html
    assert 'value="nominal"' in html
    assert 'value="real"' in html


def test_index_references_stylesheet(client):
    html = client.get("/").data.decode()
    assert 'style.css' in html


def test_index_references_javascript(client):
    html = client.get("/").data.decode()
    assert 'app.js' in html


def test_index_contains_guidance_text_not_guaranteed(client):
    html = client.get("/").data.decode()
    assert 'not a guaranteed forecast' in html


def test_index_contains_guidance_text_compare_scenarios(client):
    html = client.get("/").data.decode()
    assert 'Compare multiple scenarios' in html


def test_index_contains_guidance_text_preference_value(client):
    html = client.get("/").data.decode()
    assert 'Preference Value' in html


def test_static_css_served(client):
    resp = client.get("/static/style.css")
    assert resp.status_code == 200


def test_static_js_served(client):
    resp = client.get("/static/app.js")
    assert resp.status_code == 200
