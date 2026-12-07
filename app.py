import json
import logging
import random
from datetime import datetime, timezone
from flask import Flask, jsonify, request
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)

# Yapılandırılmış JSON Loglama Ayarı
class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "student": "Ata Celik Samiloglu",
            "service": "esof401-football-api",
        }
        return json.dumps(log_record)

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
app.logger.handlers = [handler]
app.logger.setLevel(logging.INFO)

TEAMS = {
    "GS": {"name": "Galatasaray", "attack": 85, "defense": 82},
    "FB": {"name": "Fenerbahce", "attack": 83, "defense": 80},
    "S04": {"name": "Schalke 04", "attack": 78, "defense": 76},
    "MCI": {"name": "Manchester City", "attack": 92, "defense": 89},
}

@app.route("/health", methods=["GET"])
def health():
    app.logger.info("Health check endpoint called")
    return jsonify({
        "status": "healthy",
        "service": "esof401-football-api",
        "developer": "Ata Celik Samiloglu"
    }), 200

@app.route("/teams", methods=["GET"])
def get_teams():
    app.logger.info("Team list requested")
    return jsonify(TEAMS), 200

@app.route("/simulate", methods=["POST"])
def simulate_match():
    data = request.get_json(silent=True) or {}
    home = data.get("home_team", "").upper()
    away = data.get("away_team", "").upper()

    if home not in TEAMS or away not in TEAMS:
        app.logger.error(f"Invalid team code provided: home={home}, away={away}")
        return jsonify({"error": "Invalid team code"}), 404

    if home == away:
        app.logger.warning(f"Same team selected for both sides: {home}")
        return jsonify({"error": "Home and away teams must be different"}), 400

    home_goals = random.choices([0, 1, 2, 3, 4], weights=[20, 35, 25, 15, 5])[0]
    away_goals = random.choices([0, 1, 2, 3, 4], weights=[25, 35, 25, 10, 5])[0]

    result = {
        "match": f"{TEAMS[home]['name']} vs {TEAMS[away]['name']}",
        "score": f"{home_goals} - {away_goals}",
        "home_goals": home_goals,
        "away_goals": away_goals,
    }
    app.logger.info(f"Match simulated: {result['match']} ({result['score']})")
    return jsonify(result), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)