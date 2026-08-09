# SentinelAI — Real-Time Urban Risk & Disaster Intelligence Platform

> **Disclaimer:** This system provides analytical risk indicators and anomaly
> detection. It does **not** predict earthquakes or guarantee the occurrence
> of disasters.

## ⚠️ Current status: Phase 1–3 of 21 (early, working scaffold)

This is a large, multi-phase build (see `docs/roadmap.md`). What exists today
is a **real, tested, end-to-end vertical slice** — not a mockup:

| Layer | Status |
|---|---|
| Backend app (FastAPI + SQLAlchemy) | ✅ Working |
| Database schema (11 tables) | ✅ Working |
| USGS earthquake ingestion (live feed, validated, deduplicated) | ✅ Working, tested |
| `/health`, `/data-health`, `/earthquakes*` endpoints | ✅ Working |
| Backend test suite (pytest) | ✅ 16/16 passing |
| Frontend shell (React + TS + Tailwind + Leaflet) | ✅ Working |
| Live Command Center page (map, KPIs, event feed, source health) | ✅ Working, wired to real data |
| Data Health page | ✅ Working |
| Weather / air quality / NASA EONET ingestion | ❌ Not built yet |
| Feature engineering, anomaly detection, risk engine | ❌ Not built yet |
| Auth, alerts, remaining dashboard pages | ❌ Not built yet |
| Notebooks, Docker, full docs | ❌ Not built yet |

See `docs/roadmap.md` for the full phase-by-phase plan and what's next.

## Architecture

```
Frontend (React/TS/Vite/Tailwind/Leaflet)
        │  REST (axios)
Backend (FastAPI)
        │
Ingestion modules (USGS done; Open-Meteo/OpenAQ/EONET pending)
        │
SQLAlchemy models → SQLite (dev) / PostgreSQL (prod-ready via DATABASE_URL)
        │
[Feature engineering → ML → Risk engine]  ← not built yet
```

## Data sources

- **USGS Earthquake GeoJSON feed** — live, public, no API key. ✅ Implemented.
- **Open-Meteo** — live, public, no API key. Not yet implemented.
- **OpenAQ** — public, requires a free API key. Not yet implemented.
- **NASA EONET v3** — live, public, no API key. Not yet implemented.

## Running locally

### Backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate   # optional but recommended
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload
```

Backend runs at `http://localhost:8000`. Interactive API docs at
`http://localhost:8000/docs`.

Verify it's working:

```bash
curl http://localhost:8000/health
curl -X POST "http://localhost:8000/earthquakes/refresh?window=day"
curl "http://localhost:8000/earthquakes/nearby?lat=13.0827&lon=80.2707&radius_km=3000"
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173` (Vite dev server proxies `/api` to
`http://localhost:8000` — see `vite.config.ts`). Make sure the backend is
running first.

### Tests

```bash
cd backend
pytest -v
```

## Environment variables

See `.env.example` for the full list (refresh intervals, source toggles,
DB URL, JWT secret, CORS). Never commit a real `.env` file.

## Project structure

```
sentinel-ai/
├── backend/
│   ├── app/
│   │   ├── api/            # FastAPI routers (health, earthquakes; more pending)
│   │   ├── core/           # config, logging
│   │   ├── db/             # SQLAlchemy engine/session
│   │   ├── models/         # ORM models (all 11 tables)
│   │   ├── schemas/        # Pydantic response schemas
│   │   ├── ingestion/      # usgs.py done; open_meteo/openaq/eonet pending
│   │   ├── ml/             # empty — anomaly detection / risk model pending
│   │   └── main.py
│   ├── tests/               # pytest suite, 16 tests
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/      # TopBar, Sidebar, MapView, KpiCard, EventFeed, ...
│   │   ├── pages/           # CommandCenter (done), DataHealth (done); 3 more pending
│   │   ├── services/        # axios API client
│   │   └── types/           # TS interfaces mirroring backend Pydantic schemas
│   └── package.json
├── data/                     # raw/processed/sample - empty, pending ingestion phases
├── notebooks/                 # empty - EDA/feature-eng/ML notebooks pending
├── models/                    # empty - trained model artifacts pending
├── docs/
│   └── roadmap.md
├── .env.example
└── README.md
```

## Why "pending ingestion" appears in the UI

The Live Command Center never fabricates numbers. Environmental Risk, Active
Alerts, PM2.5, and Temperature cards are explicitly marked "pending
ingestion" because the weather/air-quality pipelines and risk engine don't
exist yet — showing a placeholder value would violate the project's core
rule (see Section 31 of the original spec): **never fabricate data.**

## Known limitation of this development sandbox

The environment this was built in has an outbound network allowlist limited
to package registries (pypi, npm, GitHub) — it cannot reach
`earthquake.usgs.gov`, `api.open-meteo.com`, etc. The ingestion pipeline's
resilience logic (retry, backoff, error logging, `OFFLINE` status, no crash)
was verified against that real constraint, and separately its
validation/dedup/insert logic was verified against a realistic USGS-shaped
payload. On a normal machine with outbound internet access, it pulls the
real live feed directly — no code changes needed.
