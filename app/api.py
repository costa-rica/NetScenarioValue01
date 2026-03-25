from flask import Flask, jsonify, request
from app.calc.nsv import calculate_scenario
from app.calc.validation import validate_scenario
from app.serializers import dict_to_scenario, scenario_result_to_dict
import app.storage as storage


def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")

    # -------------------------------------------------------------------------
    # POST /api/calculate
    # -------------------------------------------------------------------------
    @app.route("/api/calculate", methods=["POST"])
    def calculate():
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"errors": ["Request body must be valid JSON."]}), 400

        try:
            scenario = dict_to_scenario(data)
        except (KeyError, TypeError, ValueError) as e:
            return jsonify({"errors": [f"Invalid input: {e}"]}), 400

        errors = validate_scenario(scenario)
        if errors:
            return jsonify({"errors": errors}), 400

        result = calculate_scenario(scenario)
        return jsonify(scenario_result_to_dict(result)), 200

    # -------------------------------------------------------------------------
    # GET /api/scenarios  — list all saved scenarios
    # -------------------------------------------------------------------------
    @app.route("/api/scenarios", methods=["GET"])
    def list_scenarios():
        return jsonify(storage.list_scenarios()), 200

    # -------------------------------------------------------------------------
    # POST /api/scenarios  — save a scenario
    # -------------------------------------------------------------------------
    @app.route("/api/scenarios", methods=["POST"])
    def save_scenario():
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"errors": ["Request body must be valid JSON."]}), 400

        try:
            scenario = dict_to_scenario(data)
        except (KeyError, TypeError, ValueError) as e:
            return jsonify({"errors": [f"Invalid input: {e}"]}), 400

        errors = validate_scenario(scenario)
        if errors:
            return jsonify({"errors": errors}), 400

        saved = storage.save_scenario(data)
        return jsonify(saved), 201

    # -------------------------------------------------------------------------
    # GET /api/scenarios/<id>  — load a single scenario
    # -------------------------------------------------------------------------
    @app.route("/api/scenarios/<scenario_id>", methods=["GET"])
    def get_scenario(scenario_id):
        scenario = storage.get_scenario(scenario_id)
        if scenario is None:
            return jsonify({"errors": ["Scenario not found."]}), 404
        return jsonify(scenario), 200

    # -------------------------------------------------------------------------
    # DELETE /api/scenarios/<id>  — delete a scenario
    # -------------------------------------------------------------------------
    @app.route("/api/scenarios/<scenario_id>", methods=["DELETE"])
    def delete_scenario(scenario_id):
        deleted = storage.delete_scenario(scenario_id)
        if not deleted:
            return jsonify({"errors": ["Scenario not found."]}), 404
        return jsonify({"deleted": scenario_id}), 200

    # -------------------------------------------------------------------------
    # POST /api/compare  — calculate and compare multiple scenarios
    # -------------------------------------------------------------------------
    @app.route("/api/compare", methods=["POST"])
    def compare():
        data = request.get_json(silent=True)
        if not data or not isinstance(data, list):
            return jsonify({"errors": ["Request body must be a JSON array of scenarios."]}), 400

        results = []
        for i, item in enumerate(data):
            try:
                scenario = dict_to_scenario(item)
            except (KeyError, TypeError, ValueError) as e:
                return jsonify({"errors": [f"Scenario {i}: Invalid input: {e}"]}), 400

            errors = validate_scenario(scenario)
            if errors:
                return jsonify({"errors": [f"Scenario {i}: {e}" for e in errors]}), 400

            result = calculate_scenario(scenario)
            results.append(scenario_result_to_dict(result))

        # Mark the scenario with the highest NSV
        if results:
            best_nsv = max(r["summary"]["net_scenario_value"] for r in results)
            for r in results:
                r["is_best"] = r["summary"]["net_scenario_value"] == best_nsv

        return jsonify(results), 200

    # -------------------------------------------------------------------------
    # Serve the frontend
    # -------------------------------------------------------------------------
    @app.route("/")
    def index():
        return app.send_static_file("index.html")

    return app
