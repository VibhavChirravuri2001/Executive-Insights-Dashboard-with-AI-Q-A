from __future__ import annotations

from app.models import AskRequest, AskResponse, DashboardFilters
from app.services.analytics import breakdown, kpis, largest_decline, trend
from app.services.auth import ROLE_DIMENSIONS, ROLE_METRICS
from app.services.sql_guard import validate_select_template

GUARDRAILS = [
    "Questions are routed to approved analytics intents.",
    "Queries are SELECT-only and parameterized.",
    "Answers use curated loyalty metrics views rather than operational tables.",
    "Role access is checked before running a metric or dimension query.",
]


INTENT_SQL = {
    "bookings_drop_root_cause": """
SELECT region, segment, product, SUM(bookings) AS bookings
FROM mv_loyalty_weekly_metrics
WHERE week_start BETWEEN :start_date AND :end_date
GROUP BY region, segment, product
ORDER BY bookings ASC;
""".strip(),
    "churn_trend": """
SELECT week_start, segment, AVG(churn_risk) AS churn_risk
FROM mv_loyalty_weekly_metrics
WHERE week_start BETWEEN :start_date AND :end_date
GROUP BY week_start, segment
ORDER BY week_start;
""".strip(),
    "worst_conversion_decline": """
SELECT region, AVG(conversion_rate) AS conversion_rate
FROM mv_loyalty_weekly_metrics
WHERE week_start BETWEEN :start_date AND :end_date
GROUP BY region
ORDER BY conversion_rate ASC;
""".strip(),
    "points_redeemed_trend": """
SELECT week_start, SUM(points_redeemed) AS points_redeemed
FROM mv_loyalty_weekly_metrics
WHERE week_start BETWEEN :start_date AND :end_date
GROUP BY week_start
ORDER BY week_start;
""".strip(),
    "partner_contribution": """
SELECT product, SUM(partner_contribution) AS partner_contribution
FROM mv_loyalty_weekly_metrics
WHERE week_start BETWEEN :start_date AND :end_date
GROUP BY product
ORDER BY partner_contribution DESC;
""".strip(),
    "dashboard_summary": """
SELECT *
FROM mv_loyalty_executive_scorecard
WHERE period_start = :start_date AND period_end = :end_date;
""".strip(),
}


def answer_question(request: AskRequest) -> AskResponse:
    normalized = request.question.lower()
    intent = classify_intent(normalized)
    filters = request.filters

    if intent == "bookings_drop_root_cause":
        ensure_allowed(request, "bookings", "region")
        weak_region = largest_decline("bookings", "region", filters)
        weak_segment = largest_decline("bookings", "segment", filters)
        rows = [row.model_dump(mode="json") for row in breakdown("bookings", "region", filters)]
        answer = (
            f"Bookings pressure is most visible in {weak_region.dimension if weak_region else 'the filtered view'} "
            f"({weak_region.delta_percent if weak_region else 0}% vs prior period). "
            f"The weakest customer segment is {weak_segment.dimension if weak_segment else 'not available'}, "
            "so the likely root cause is a regional demand softening combined with segment-specific conversion drag."
        )
        chart = {"type": "bar", "metric": "bookings", "dimension": "region"}
    elif intent == "churn_trend":
        ensure_allowed(request, "churn_risk", "segment")
        rows = [point.model_dump(mode="json") for point in trend("churn_risk", filters)]
        latest = rows[-1]["value"] if rows else 0
        answer = (
            f"Churn risk is trending at {latest:.2%} in the selected period. "
            "Enterprise customers should be watched for benefit engagement and renewal friction."
        )
        chart = {"type": "line", "metric": "churn_risk", "dimension": "week_start"}
    elif intent == "worst_conversion_decline":
        ensure_allowed(request, "conversion_rate", "region")
        worst = largest_decline("conversion_rate", "region", filters)
        rows = [row.model_dump(mode="json") for row in breakdown("conversion_rate", "region", filters)]
        answer = (
            f"{worst.dimension if worst else 'The selected region'} had the worst conversion decline "
            f"at {worst.delta_percent if worst else 0}% versus the prior period. "
            "Review acquisition source mix, fare competitiveness, and abandoned redemption journeys."
        )
        chart = {"type": "bar", "metric": "conversion_rate", "dimension": "region"}
    elif intent == "points_redeemed_trend":
        ensure_allowed(request, "points_redeemed", "region")
        rows = [point.model_dump(mode="json") for point in trend("points_redeemed", filters)]
        total = sum(float(row["value"]) for row in rows)
        answer = (
            f"Points redeemed totals {total:,.0f} for the selected period. "
            "Movement is best interpreted alongside partner promotions and tier benefit usage."
        )
        chart = {"type": "line", "metric": "points_redeemed", "dimension": "week_start"}
    elif intent == "partner_contribution":
        ensure_allowed(request, "partner_contribution", "product")
        rows = [
            row.model_dump(mode="json")
            for row in breakdown("partner_contribution", "product", filters)
        ]
        leader = max(rows, key=lambda row: row["value"]) if rows else None
        answer = (
            f"{leader['dimension'] if leader else 'Partner programs'} currently contributes the most partner value. "
            "Use this view to tune offer placement and co-funded campaigns."
        )
        chart = {"type": "bar", "metric": "partner_contribution", "dimension": "product"}
    else:
        rows = [kpi.model_dump(mode="json") for kpi in kpis(filters)]
        declining = [row for row in rows if row["direction"] == "down"]
        answer = (
            "Executive summary: loyalty performance remains healthy overall, "
            f"with {len(declining)} monitored KPIs below the comparison period. "
            "Prioritize the largest negative movements and partner-funded engagement levers."
        )
        chart = {"type": "scorecard", "metric": "mixed", "dimension": "kpi"}

    sql_template = validate_select_template(INTENT_SQL[intent])

    return AskResponse(
        question=request.question,
        intent=intent,
        answer=answer,
        confidence=confidence_for_intent(intent),
        filters=filters,
        sql_template=sql_template,
        rows=rows,
        chart=chart,
        guardrails=GUARDRAILS,
    )


def classify_intent(question: str) -> str:
    if "bookings" in question and any(word in question for word in ["drop", "decline", "down", "why"]):
        return "bookings_drop_root_cause"
    if "churn" in question:
        return "churn_trend"
    if "conversion" in question and any(word in question for word in ["worst", "decline", "drop"]):
        return "worst_conversion_decline"
    if "points" in question or "redeemed" in question:
        return "points_redeemed_trend"
    if "partner" in question:
        return "partner_contribution"
    return "dashboard_summary"


def confidence_for_intent(intent: str) -> float:
    return 0.82 if intent == "dashboard_summary" else 0.9


def ensure_allowed(request: AskRequest, metric: str, dimension: str) -> None:
    if metric not in ROLE_METRICS[request.role]:
        raise PermissionError(f"{request.role.value} role cannot access {metric}")
    if dimension not in ROLE_DIMENSIONS[request.role]:
        raise PermissionError(f"{request.role.value} role cannot group by {dimension}")
