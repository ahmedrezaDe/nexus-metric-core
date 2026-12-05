# Nexus Metric Core

**Catch the numbers that suddenly look wrong, and get a plain-English explanation of why.**

Nexus Metric Core is an open, self-hosted toolkit for metric anomaly detection with LLM explanations. It has two parts:

- **[Pulse](pulse/README.md)**: a tiny tool for business metrics. Point it at a CSV of daily revenue, signups or refunds and it posts a short, readable alert to Slack when something moves far outside its normal range. One dependency, no database.
- **Telemetry lab**: a full FastAPI + PostgreSQL + Next.js stack that streams synthetic telemetry, flags anomalies with an Isolation Forest, and asks a local or cloud LLM to explain them.

![Python](https://img.shields.io/badge/Python-3.11+-blue?style=flat-square&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?style=flat-square&logo=fastapi)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Isolation_Forest-f39c12?style=flat-square&logo=scikit-learn)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-storage-336791?style=flat-square&logo=postgresql)
![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)

![Nexus Metric Core dashboard](docs/screenshot.png)

---

## Features

- **Robust anomaly detection.** Pulse uses a median/MAD z-score over a 28-day window, so one old spike doesn't hide a new one. The telemetry lab uses scikit-learn's `IsolationForest` on two-feature vectors per domain.
- **Explanations people can read.** Anomalies are turned into short summaries by any OpenAI-compatible LLM (Groq, OpenAI, or a local llama.cpp server). If the LLM is down, Pulse still sends a clear template message.
- **Slack alerts.** Pulse posts to a Slack incoming webhook, or prints a dry run when none is set.
- **Four demo domains.** The lab simulates industrial (pressure, vibration), fintech (pricing delta, stream velocity), cyber (latency, packet volume) and ERP (capital impact, tax variance) signals, with anomalies injected at a 5% rate.
- **Self-hosted.** Your data stays on your machine. Docker Compose runs the database in one command.

## Quickstart: Pulse (1 minute)

Needs Python 3.11 or newer.

```bash
git clone https://github.com/ahmedrezaDe/nexus-metric-core.git
cd nexus-metric-core
pip install -r pulse/requirements.txt
python -m pulse.sample metrics.csv   # writes 60 days of demo data with a refund spike
python -m pulse metrics.csv          # prints the alert (dry run)
```

Expected output:

```text
[pulse] (dry run, no SLACK_WEBHOOK_URL) :chart_with_upwards_trend: *refunds* up 308.9% on 2026-03-01
refunds was 36 on 2026-03-01, 308.9% above its usual 9. That is well outside its normal day-to-day range.
```

To post to Slack, set `SLACK_WEBHOOK_URL` and run it again. See the [Pulse README](pulse/README.md) for the CSV format, LLM settings and cron setup.

## Quickstart: telemetry lab

Needs Docker, Python 3.11+ and Node.js 20+.

**1. Start PostgreSQL**

```bash
docker compose up -d nexus-db
```

**2. Start the backend** (in a new terminal)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
echo "DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/nebula_db" > .env
uvicorn app.main:app --reload
```

The API runs at http://localhost:8000 (interactive docs at `/docs`). A background worker starts writing synthetic telemetry right away.

**3. Choose an LLM for explanations** (optional)

Cloud, via Groq. Add to `backend/.env`:

```env
INFERENCE_MODE=cloud
GROQ_API_KEY=your_api_key
```

Or local, via llama.cpp. Download `Mistral-7B-Instruct-v0.3.Q4_K_M.gguf` (about 4 GB, not included) into `backend/models/`, then:

```bash
pip install "llama-cpp-python[server]"
python -m llama_cpp.server --model ./models/Mistral-7B-Instruct-v0.3.Q4_K_M.gguf --host 127.0.0.1 --port 8080 --n_ctx 2048
```

The backend calls `http://127.0.0.1:8080/v1/chat/completions` by default. Set `LOCAL_LLM_URL` in `backend/.env` to use another address.

**4. Start the dashboard** (in a new terminal)

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:3000. The dashboard currently runs on locally generated demo data and does not yet read from the backend WebSocket.

## API

| Method | Path | What it does |
| --- | --- | --- |
| `GET` | `/` | Health check |
| `POST` | `/api/v1/ingest` | Ingest a telemetry reading |
| `POST` | `/api/v1/erp/ingest` | Ingest an ERP ledger event |
| `GET` | `/api/v1/history` | Recent telemetry |
| `GET` | `/api/v1/anomalies` | Detected anomalies |
| `GET` | `/api/v1/insights` | LLM explanations |

## How it fits together

```text
Synthetic telemetry ──▶ PostgreSQL ──▶ Isolation Forest ──▶ Anomaly record
                                                               │
                                     Local or cloud LLM ◀──────┘
                                               │
                                     FastAPI + WebSocket ──▶ Next.js dashboard
```

More detail in [HOW_IT_WORKS.md](HOW_IT_WORKS.md).

## Tech stack

| Layer | Tools |
| --- | --- |
| Detection | scikit-learn (Isolation Forest), NumPy, pandas, robust z-score (Pulse) |
| Backend | FastAPI, SQLAlchemy, Pydantic Settings, Uvicorn |
| Storage | PostgreSQL 15 (TimescaleDB image, standard Postgres features only) |
| LLM | Groq, or any OpenAI-compatible endpoint, or llama.cpp with Mistral 7B |
| Frontend | Next.js 16, React 19, Tailwind CSS, Framer Motion |
| Ops | Docker Compose, Slack incoming webhooks |

## Project layout

```text
pulse/       Pulse: CSV in, Slack alert out
backend/     FastAPI service, Isolation Forest, LLM client, data streamer
frontend/    Next.js dashboard
tests/       Pulse smoke test (python -m pytest tests)
docs/        Screenshot and GitHub Pages landing page
```

## Roadmap

See [ROADMAP.md](ROADMAP.md).

## How it was built

Designed and specified by me (Ahmed Reza). Much of the code was written with AI coding assistants, then reviewed, run and tested by me.

## License

[MIT](LICENSE). Use it, change it and ship it, including commercially.
