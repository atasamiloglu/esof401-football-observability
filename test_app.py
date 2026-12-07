import pytest
from app import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "healthy"

def test_simulate_success(client):
    res = client.post("/simulate", json={"home_team": "GS", "away_team": "S04"})
    assert res.status_code == 200
    assert "score" in res.get_json()

def test_simulate_same_team_warning(client):
    res = client.post("/simulate", json={"home_team": "GS", "away_team": "GS"})
    assert res.status_code == 400

def test_simulate_invalid_team_error(client):
    res = client.post("/simulate", json={"home_team": "GS", "away_team": "XXX"})
    assert res.status_code == 404