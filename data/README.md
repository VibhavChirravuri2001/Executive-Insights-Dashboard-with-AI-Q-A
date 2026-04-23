# Data Layer

The MVP ships with deterministic in-memory data for fast local demos and a Postgres bootstrap script for a production-shaped analytics story.

## Postgres Views

- `loyalty_weekly_metrics`: raw weekly loyalty fact table
- `mv_loyalty_weekly_metrics`: curated weekly metrics view used by guarded Q&A templates
- `mv_loyalty_executive_scorecard`: executive scorecard view used by summary generation

## Why Materialized Views

The dashboard reads from precomputed business metrics rather than operational booking, member, or partner transaction tables. That gives the AI layer a narrower and safer surface:

- stable column names
- SELECT-only query patterns
- predictable row counts
- role-based metric and dimension checks
- faster dashboard response times
