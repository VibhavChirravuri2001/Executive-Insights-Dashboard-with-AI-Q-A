# Loyalty Performance Insights Platform Roadmap

## Problem

Airline loyalty leadership needs fast, trustworthy explanations for movement in bookings, points redemption, tier upgrades, partner contribution, churn risk, and benefit usage. Standard dashboards show what changed, but analysts still spend time translating those movements into executive-ready answers.

## Primary Users

- VP Loyalty and customer strategy leaders
- Revenue and partnerships managers
- Loyalty operations analysts
- Regional general managers
- Executive assistants preparing weekly business reviews

## Domain Metrics

- Active members
- Points redeemed
- Redemption liability
- Tier upgrades
- Partner contribution
- Benefit usage
- Conversion rate
- Churn risk
- Bookings and loyalty-attributed revenue

## Core User Flows

1. Filter the dashboard by date, region, product, and customer segment.
2. Compare KPIs against a previous period.
3. Ask a natural-language question such as "Why did bookings drop last week?"
4. Receive a controlled answer grounded in approved query templates.
5. Open an executive summary for leadership-ready language.
6. Export the current view to CSV or a board-style PDF package.
7. Save a view for weekly business review reuse.

## Guarded AI Approach

The MVP uses template routing before any generated SQL:

- Classify the user question into a known analytics intent.
- Validate user role, filter values, and allowed dimensions.
- Run a parameterized SELECT-only query against curated views.
- Return numbers, supporting rows, and an explanation.
- Refuse or rephrase unsupported requests.

Future text-to-SQL can be added behind the same guardrails, but only with schema constraints, SELECT validation, denylisted functions, query timeout limits, and audit logging.

## Build Sequence

1. Commit product docs and repo scaffold.
2. Commit backend analytics API and sample data service.
3. Commit guarded Q&A and summary generation.
4. Commit frontend dashboard and AI Q&A UX.
5. Commit tests, SQL views, and export artifacts.

## Differentiators

- "Explain this chart" actions beside each KPI
- Anomaly detection summaries with likely root causes
- Weekly executive brief endpoint
- Role-based access for executive, analyst, and partner roles
- One-click CSV and PDF exports
- Saved views that preserve filters and dashboard context
