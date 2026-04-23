# Local Runbook

## Backend

```bash
cd backend
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Useful endpoints:

- `GET /health`
- `GET /api/kpis`
- `GET /api/trends/loyalty_revenue`
- `GET /api/breakdowns/conversion_rate?dimension=region`
- `GET /api/summary`
- `POST /api/ask`

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

## Postgres and Redis

```bash
docker compose up -d
```

The bootstrap script creates `loyalty_weekly_metrics`, `mv_loyalty_weekly_metrics`, and `mv_loyalty_executive_scorecard`.

## Validation

```bash
cd backend
pytest

cd ../frontend
npm run typecheck
```

## Q&A Guardrails

The Q&A router classifies a question into an approved intent, checks role access, validates that the SQL template is a single SELECT statement, and returns the supporting rows plus executive-ready language.
