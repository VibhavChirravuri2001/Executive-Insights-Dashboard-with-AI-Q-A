# Deployment Notes

## Target Shape

This repository is intentionally structured as a small production-style monorepo:

- Next.js frontend deployed to Vercel, Netlify, or a container platform
- FastAPI backend deployed to Render, Fly.io, Railway, ECS, or Kubernetes
- Postgres for curated loyalty metrics tables and materialized views
- Redis for short-lived dashboard and Q&A response caching

## Backend Environment

Required variables:

- `DATABASE_URL`
- `REDIS_URL`
- `ALLOWED_ORIGINS`

The MVP uses deterministic in-memory data for a zero-setup demo. The Postgres bootstrap in `data/postgres_init.sql` shows the production data model and materialized views that the guarded Q&A templates are designed to query.

## Frontend Environment

Required variable:

- `NEXT_PUBLIC_API_BASE_URL`

For local development, use `http://localhost:8000`. If port `8000` is already occupied, start the backend on another port and update this value.

## Release Checklist

1. Run backend tests with `pytest tests`.
2. Run frontend typecheck and build with `npm run typecheck` and `npm run build`.
3. Confirm CORS allows the deployed frontend origin.
4. Confirm partner role cannot access executive summaries or unsupported dimensions.
5. Refresh materialized views after loading new weekly loyalty metrics.
6. Export a board summary and sample CSV for a smoke test.

## AI Safety Posture

The Q&A layer uses approved intent routing and SQL templates. Keep this posture as the app evolves:

- allow only SELECT statements
- validate generated or configured SQL before execution
- query curated metrics views, not raw operational tables
- enforce role access before query execution
- audit question, intent, role, filters, and template id
- set query timeouts and row limits in the database layer
