# ESOF401 Final Assignment: From Code to Production
**Student:** Ata Çelik Şamiloğlu  
**Course:** ESOF401 – Software Deployment & Maintenance  

## Overview
A lightweight Flask REST API that simulates football matches, exposes Prometheus metrics, and produces structured JSON logs. The application is containerized with Docker, orchestrated via Docker Compose, monitored with Prometheus & Grafana, and tested/packaged automatically using GitHub Actions.

## Endpoints
- `GET /health` – Application health check
- `GET /teams` – Returns available football teams and ratings
- `POST /simulate` – Simulates a match between two teams (`{"home_team": "GS", "away_team": "S04"}`)
- `GET /metrics` – Exposes HTTP request and latency metrics for Prometheus

## How to Run (Reproducibility)
1. Clone the repository:
   ```bash
   git clone [https://github.com/atasamiloglu/esof401-football-observability.git](https://github.com/atasamiloglu/esof401-football-observability.git)
   cd esof401-football-observability
   ```
2. Start the entire stack (Flask API, Prometheus, Grafana):
   ```bash
   docker compose up --build -d
   ```
3. Access the services:
   - **API Health:** http://localhost:5000/health
   - **Prometheus:** http://localhost:9090
   - **Grafana:** http://localhost:3000 (Default credentials: `admin` / `admin`)

## Running Automated Tests
```bash
pip install -r requirements.txt
pytest
```