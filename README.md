# ESOF401 Football Match Simulator — DevOps & Observability Project

**Author:** Ata Çelik Şamiloğlu  
**Course:** ESOF401 – Software Deployment and Maintenance (2026–2027)  
**Instructor:** Volkan Abur, PhD, PMP  

---

## Overview
A containerized Python Flask web application and REST API that simulates football matches among 12 European and Turkish clubs. Designed for the ESOF401 term project, this repository demonstrates an end-to-end DevOps lifecycle covering **container packaging**, **automated CI/CD pipelines**, **real-time metrics monitoring**, and **centralized structured JSON logging**.

---

## Architecture & Tech Stack
* **Application:** Python 3.11, Flask, Prometheus Client (Interactive Web UI + REST API)
* **Packaging & Orchestration:** Docker & Docker Compose (5 containers running on an isolated `monitoring` bridge network)
* **CI/CD Pipeline:** GitHub Actions (`.github/workflows/ci.yml` — automated `pytest` suite & Docker image build)
* **Monitoring:** Prometheus (`:9090`) & Grafana (`:3000`)
* **Logging (Bonus Phase):** Grafana Loki (`:3100`) & Promtail (centralized structured JSON log aggregation and level-based filtering)

---

## Repository Structure
```text
.
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI pipeline (test & Docker build)
├── app.py                      # Flask Web UI, REST API, Prometheus metrics & JSON logger
├── test_app.py                 # Automated unit & integration tests (pytest)
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Application container image definition
├── docker-compose.yml          # Multi-container orchestration (API, Prometheus, Loki, Promtail, Grafana)
├── prometheus.yml              # Prometheus scrape configuration
├── loki-config.yml             # Grafana Loki storage & schema configuration
├── promtail-config.yml         # Promtail Docker log collector & JSON parser configuration
└── README.md                   # Project documentation & quick-start guide
```

---

## API Endpoints & Web UI
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Interactive Web UI for simulating matches and viewing recent scores |
| `GET` | `/health` | Service health check returning JSON status (`200 OK`) |
| `GET` | `/teams` | Lists all 12 available clubs and their strength ratings |
| `POST` | `/simulate` | Simulates a match (`{"home_team": "GS", "away_team": "S04"}`) |
| `GET` | `/metrics` | Exposes Prometheus metrics (`http_requests_total`, `http_request_duration_seconds`) |

---

## Quick Start (Local Production)

### Prerequisites
* Docker Engine & Docker Compose v2+
* Git

### 1. Clone the Repository
```bash
git clone https://github.com/atasamiloglu/esof401-football-observability.git
cd esof401-football-observability
```

### 2. Build and Start All 5 Services
```bash
docker compose up --build -d
```

### 3. Access the Services
* **Match Simulator Web UI:** http://localhost:5000
* **Grafana Dashboards & Loki Explore:** http://localhost:3000 *(Default login: `admin` / `admin`)*
* **Prometheus Targets & Metrics:** http://localhost:9090
* **Loki Readiness Check:** http://localhost:3100/ready

### 4. Generate Sample Traffic & Logs
* **Normal Traffic (`INFO`):** Open http://localhost:5000, select two different teams, and click **Simulate Match**.
* **Validation Warning (`WARNING`):** Select the same team for both home and away and click **Simulate Match** (`400 Bad Request`).
* **Invalid Input Error (`ERROR`):** Send an unknown team code to `/simulate` (`404 Not Found`):
  ```bash
  curl -X POST http://localhost:5000/simulate \
       -H "Content-Type: application/json" \
       -d '{"home_team": "XXX", "away_team": "GS"}'
  ```

### 5. Stop the Environment
```bash
docker compose down
```

---

## Running Automated Tests Locally
```bash
pip install -r requirements.txt
pytest -v
```