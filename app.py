import time
import random
import logging
import json
from datetime import datetime, timezone
from flask import Flask, request, jsonify, render_template_string
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

# Structured JSON Logger Setup
class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": "esof401-football-api",
            "student": "Ata Celik Samiloglu",
            "message": record.getMessage(),
        }
        if hasattr(record, "extra_data"):
            log_entry.update(record.extra_data)
        return json.dumps(log_entry)

logger = logging.getLogger("football_api")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger.handlers = [handler]

# Prometheus Metrics
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP Requests",
    ["method", "endpoint", "status"]
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP Request Latency",
    ["endpoint"]
)

# Expanded Team Pool (12 Teams)
TEAMS = {
    "GS": {"name": "Galatasaray", "rating": 83},
    "S04": {"name": "FC Schalke 04", "rating": 76},
    "FB": {"name": "Fenerbahce", "rating": 82},
    "BJK": {"name": "Besiktas", "rating": 79},
    "TS": {"name": "Trabzonspor", "rating": 77},
    "RMA": {"name": "Real Madrid", "rating": 91},
    "BAR": {"name": "FC Barcelona", "rating": 89},
    "MCI": {"name": "Manchester City", "rating": 90},
    "LIV": {"name": "Liverpool", "rating": 88},
    "BAY": {"name": "Bayern Munich", "rating": 89},
    "INT": {"name": "Inter Milan", "rating": 87},
    "PSG": {"name": "Paris Saint-Germain", "rating": 86},
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ESOF401 Match Simulator | Ata Celik Samiloglu</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #0f172a;
            color: #f8fafc;
            margin: 0;
            padding: 2rem;
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        .container {
            max-width: 680px;
            width: 100%;
            background: #1e293b;
            border-radius: 16px;
            padding: 2rem;
            box-shadow: 0 10px 25px rgba(0,0,0,0.4);
            border: 1px solid #334155;
        }
        h1 { margin-top: 0; font-size: 1.6rem; color: #38bdf8; text-align: center; }
        .subtitle { text-align: center; color: #94a3b8; font-size: 0.9rem; margin-bottom: 1.5rem; }
        .controls {
            display: grid;
            grid-template-columns: 1fr auto 1fr;
            gap: 1rem;
            align-items: center;
            margin-bottom: 1.5rem;
        }
        select {
            width: 100%;
            padding: 0.75rem;
            border-radius: 8px;
            background: #0f172a;
            color: #f8fafc;
            border: 1px solid #475569;
            font-size: 1rem;
        }
        .vs { font-weight: bold; color: #f59e0b; font-size: 1.2rem; }
        button {
            width: 100%;
            padding: 0.85rem;
            background: #10b981;
            color: #0f172a;
            font-weight: bold;
            font-size: 1rem;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            transition: background 0.2s;
        }
        button:hover { background: #059669; color: #fff; }
        .scoreboard {
            margin-top: 1.5rem;
            padding: 1.5rem;
            background: #0f172a;
            border-radius: 12px;
            text-align: center;
            border: 1px solid #334155;
            display: none;
        }
        .score { font-size: 2.5rem; font-weight: 800; color: #38bdf8; margin: 0.5rem 0; }
        .winner { color: #10b981; font-weight: 600; }
        .error { color: #f87171; font-weight: 600; }
        .history { margin-top: 1.5rem; }
        .history h3 { font-size: 1rem; color: #94a3b8; border-bottom: 1px solid #334155; padding-bottom: 0.5rem; }
        .history-item {
            display: flex;
            justify-content: space-between;
            padding: 0.5rem 0;
            border-bottom: 1px solid #1e293b;
            font-size: 0.95rem;
        }
        .links {
            margin-top: 1.5rem;
            display: flex;
            justify-content: center;
            gap: 1.5rem;
            font-size: 0.85rem;
        }
        .links a { color: #38bdf8; text-decoration: none; }
        .links a:hover { text-decoration: underline; }
    </style>
</head>
<body>
    <div class="container">
        <h1>⚽ Football Match Simulator</h1>
        <div class="subtitle">ESOF401 Production Observability Demo • Ata Çelik Şamiloğlu</div>

        <div class="controls">
            <select id="homeTeam">
                {% for code, info in teams.items() %}
                <option value="{{ code }}" {% if code == 'GS' %}selected{% endif %}>{{ info.name }} ({{ info.rating }})</option>
                {% endfor %}
            </select>
            <div class="vs">VS</div>
            <select id="awayTeam">
                {% for code, info in teams.items() %}
                <option value="{{ code }}" {% if code == 'S04' %}selected{% endif %}>{{ info.name }} ({{ info.rating }})</option>
                {% endfor %}
            </select>
        </div>

        <button onclick="simulateMatch()">Simulate Match</button>

        <div id="scoreboard" class="scoreboard"></div>

        <div class="history" id="historyBox" style="display:none;">
            <h3>Recent Matches</h3>
            <div id="historyList"></div>
        </div>

        <div class="links">
            <a href="/health" target="_blank">/health</a>
            <a href="/teams" target="_blank">/teams</a>
            <a href="/metrics" target="_blank">/metrics</a>
            <a href="http://localhost:3000" target="_blank">Grafana Dashboard</a>
        </div>
    </div>

    <script>
        async function simulateMatch() {
            const home = document.getElementById('homeTeam').value;
            const away = document.getElementById('awayTeam').value;
            const board = document.getElementById('scoreboard');

            const res = await fetch('/simulate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ home_team: home, away_team: away })
            });
            const data = await res.json();
            board.style.display = 'block';

            if (!res.ok) {
                board.innerHTML = `<div class="error">⚠️ ${data.error}</div>`;
                return;
            }

            board.innerHTML = `
                <div><strong>${data.home_team}</strong> vs <strong>${data.away_team}</strong></div>
                <div class="score">${data.score}</div>
                <div class="winner">Result: ${data.winner}</div>
            `;

            const historyBox = document.getElementById('historyBox');
            const historyList = document.getElementById('historyList');
            historyBox.style.display = 'block';
            const item = document.createElement('div');
            item.className = 'history-item';
            item.innerHTML = `<span>${data.home_team} vs ${data.away_team}</span><strong>${data.score}</strong>`;
            historyList.prepend(item);
        }
    </script>
</body>
</html>
"""

@app.before_request
def start_timer():
    request.start_time = time.time()

@app.after_request
def record_metrics(response):
    latency = time.time() - getattr(request, "start_time", time.time())
    endpoint = request.path
    REQUEST_COUNT.labels(method=request.method, endpoint=endpoint, status=response.status_code).inc()
    REQUEST_LATENCY.labels(endpoint=endpoint).observe(latency)
    return response

@app.route("/", methods=["GET"])
def index():
    return render_template_string(HTML_TEMPLATE, teams=TEAMS)

@app.route("/health", methods=["GET"])
def health():
    logger.info("Health check requested", extra={"extra_data": {"endpoint": "/health"}})
    return jsonify({
        "status": "healthy",
        "service": "esof401-football-api",
        "developer": "Ata Celik Samiloglu"
    }), 200

@app.route("/teams", methods=["GET"])
def get_teams():
    logger.info("Teams list requested", extra={"extra_data": {"endpoint": "/teams", "team_count": len(TEAMS)}})
    return jsonify({"teams": TEAMS}), 200

@app.route("/simulate", methods=["POST"])
def simulate_match():
    data = request.get_json(silent=True) or {}
    home = data.get("home_team", "").upper()
    away = data.get("away_team", "").upper()

    if home not in TEAMS or away not in TEAMS:
        logger.error(
            "Invalid team code provided",
            extra={"extra_data": {"endpoint": "/simulate", "home_team": home, "away_team": away}}
        )
        return jsonify({"error": "Invalid team code. Check /teams for valid options."}), 404

    if home == away:
        logger.warning(
            "Same team selected for home and away",
            extra={"extra_data": {"endpoint": "/simulate", "team": home}}
        )
        return jsonify({"error": "Home and away teams must be different."}), 400

    home_rating = TEAMS[home]["rating"] + 3
    away_rating = TEAMS[away]["rating"]

    home_goals = max(0, int(random.gauss((home_rating / 45), 1.1)))
    away_goals = max(0, int(random.gauss((away_rating / 48), 1.1)))

    if home_goals > away_goals:
        winner = TEAMS[home]["name"]
    elif away_goals > home_goals:
        winner = TEAMS[away]["name"]
    else:
        winner = "Draw"

    result = {
        "home_team": TEAMS[home]["name"],
        "away_team": TEAMS[away]["name"],
        "score": f"{home_goals} - {away_goals}",
        "winner": winner
    }

    logger.info(
        "Match simulated successfully",
        extra={"extra_data": {"endpoint": "/simulate", "result": result}}
    )
    return jsonify(result), 200

@app.route("/metrics", methods=["GET"])
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)