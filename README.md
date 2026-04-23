# Executive Insights Dashboard with AI Q&A

Loyalty Performance Insights Platform is a consulting-style analytics product for airline loyalty leaders. It combines a traditional KPI dashboard with a guarded AI question layer so non-technical stakeholders can ask business questions without receiving unsafe, unrestricted SQL access.

## Product Direction

The MVP focuses on airline loyalty analytics:

- Total points redeemed and liability movement
- Active loyalty members and member growth
- Tier upgrades, downgrade risk, and elite mix
- Partner contribution across cards, hotels, retail, and car rental
- Benefit usage and redemption trends
- Region, product, segment, and date filters
- Natural-language Q&A backed by controlled query templates
- Executive summaries, root-cause narratives, saved views, and exports

## Architecture

```mermaid
flowchart LR
  UI["Next.js Dashboard"] --> API["FastAPI API"]
  API --> Metrics["Postgres Metrics Views"]
  API --> AI["Guarded Q&A Router"]
  AI --> Templates["Approved Query Templates"]
  Templates --> Metrics
  API --> Cache["Redis Cache"]
  API --> Exports["PDF/CSV Exports"]
```

The AI layer deliberately avoids raw unrestricted text-to-SQL. User questions are matched to approved, schema-aware query intents. Each intent maps to a parameterized analytics query that only reads from curated metrics views.

## Repo Layout

```text
backend/     FastAPI service, analytics logic, Q&A guardrails, tests
frontend/    Next.js dashboard experience
data/        Seed data and SQL materialized-view definitions
docs/        Product roadmap and architecture notes
```

## MVP Milestones

1. Product plan, architecture, and data model
2. FastAPI analytics service with guarded Q&A
3. Next.js dashboard with charts, KPIs, filters, saved views, and exports
4. Seed data, SQL views, tests, and local run docs
5. GitHub push with a clean multi-commit history

## Local Development

Backend:

```bash
cd backend
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

The frontend expects `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000` unless configured otherwise.

## Quality Gates

```bash
cd backend
pytest tests

cd ../frontend
npm install
npm run typecheck
npm run build
```

CI runs backend tests and frontend typecheck/build on pushes and pull requests to `main`.
