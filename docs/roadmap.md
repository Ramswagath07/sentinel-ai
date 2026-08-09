# SentinelAI — Development Roadmap

Tracking against the 21 phases in the master spec.

| Phase | Description | Status |
|---|---|---|
| 1 | Project setup + architecture | ✅ Done |
| 2 | Database (11 tables, indexes, dedup constraints) | ✅ Done |
| 3 | USGS ingestion (live, validated, deduplicated, tested) | ✅ Done |
| 4 | Weather ingestion (Open-Meteo) | ⬜ Next |
| 5 | OpenAQ ingestion | ⬜ Pending |
| 6 | NASA EONET ingestion | ⬜ Pending |
| 7 | Data validation (partially done inside USGS module; needs generalizing) | 🟡 Partial |
| 8 | Background refresh (APScheduler) | ⬜ Pending |
| 9 | EDA notebook | ⬜ Pending |
| 10 | Feature engineering | ⬜ Pending |
| 11 | Anomaly detection (Isolation Forest) | ⬜ Pending |
| 12 | Risk scoring engine | ⬜ Pending |
| 13 | Remaining FastAPI endpoints (weather, air quality, events, risk, anomalies, alerts) | ⬜ Pending |
| 14 | React dashboard — Command Center + Data Health done, 3 pages left | 🟡 Partial |
| 15 | Interactive map — done for earthquakes, needs events/AQ layers | 🟡 Partial |
| 16 | Authentication (JWT) | ⬜ Pending |
| 17 | Alerts | ⬜ Pending |
| 18 | Testing — backend has 16 tests; frontend has none yet | 🟡 Partial |
| 19 | Dockerization — backend Dockerfile exists; no docker-compose or frontend Dockerfile yet | 🟡 Partial |
| 20 | Documentation | 🟡 Partial (this doc + README) |
| 21 | Deployment preparation | ⬜ Pending |

## Immediate next steps (in order)

1. **Weather ingestion (Open-Meteo)** — mirrors the USGS module's shape:
   fetch → validate → normalize → dedup → store, plus `/weather/current` and
   `/weather/history` endpoints, plus a weather card on the dashboard.
2. **OpenAQ ingestion** — same shape; must handle "no sensor near this
   location" gracefully (spec requirement — never fabricate missing AQ data).
3. **NASA EONET ingestion** — natural events, plus map markers for them.
4. **Generalize the validation layer** — right now validation logic lives
   inside `ingestion/usgs.py`; Phase 7 asks for a proper shared data-quality
   report across all sources.
5. **APScheduler background refresh** — currently ingestion only runs via
   manual `POST /earthquakes/refresh`; needs to run automatically per the
   configured intervals in `.env.example`.
6. Then: feature engineering → anomaly detection → risk engine → remaining
   dashboard pages → auth → alerts → notebooks → Docker Compose → final docs
   and deliverables (resume bullets, interview Q&A, etc. per spec Section 35).
