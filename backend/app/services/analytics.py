from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from statistics import mean

from app.data import SEED_ROWS
from app.models import (
    Anomaly,
    BreakdownRow,
    ChartExplanation,
    DashboardFilters,
    DimensionName,
    KPI,
    MetricName,
    TrendPoint,
)

METRIC_LABELS: dict[MetricName, str] = {
    "active_members": "Active members",
    "bookings": "Loyalty bookings",
    "points_redeemed": "Points redeemed",
    "tier_upgrades": "Tier upgrades",
    "partner_contribution": "Partner contribution",
    "benefit_usage": "Benefit usage",
    "conversion_rate": "Conversion rate",
    "churn_risk": "Churn risk",
    "loyalty_revenue": "Loyalty revenue",
}

METRIC_UNITS: dict[MetricName, str] = {
    "active_members": "count",
    "bookings": "count",
    "points_redeemed": "points",
    "tier_upgrades": "count",
    "partner_contribution": "currency",
    "benefit_usage": "count",
    "conversion_rate": "percent",
    "churn_risk": "percent",
    "loyalty_revenue": "currency",
}

AVERAGE_METRICS = {"conversion_rate", "churn_risk"}


def default_filters(filters: DashboardFilters | None = None) -> DashboardFilters:
    latest = max(row["week_start"] for row in SEED_ROWS)
    base = filters or DashboardFilters()
    return DashboardFilters(
        start_date=base.start_date or latest - timedelta(days=35),
        end_date=base.end_date or latest,
        region=base.region,
        product=base.product,
        segment=base.segment,
    )


def filtered_rows(filters: DashboardFilters | None = None) -> list[dict]:
    effective = default_filters(filters)
    rows = []
    for row in SEED_ROWS:
        if row["week_start"] < effective.start_date or row["week_start"] > effective.end_date:
            continue
        if effective.region and row["region"] != effective.region.value:
            continue
        if effective.product and row["product"] != effective.product.value:
            continue
        if effective.segment and row["segment"] != effective.segment.value:
            continue
        rows.append(row)
    return rows


def previous_period_filters(filters: DashboardFilters | None = None) -> DashboardFilters:
    effective = default_filters(filters)
    span = (effective.end_date - effective.start_date).days + 1
    return DashboardFilters(
        start_date=effective.start_date - timedelta(days=span),
        end_date=effective.end_date - timedelta(days=span),
        region=effective.region,
        product=effective.product,
        segment=effective.segment,
    )


def aggregate(rows: list[dict], metric: MetricName) -> float:
    if not rows:
        return 0
    values = [float(row[metric]) for row in rows]
    if metric in AVERAGE_METRICS:
        return round(mean(values), 4)
    return round(sum(values), 2)


def delta_percent(current: float, previous: float) -> float:
    if previous == 0:
        return 0
    return round(((current - previous) / previous) * 100, 2)


def direction(delta: float) -> str:
    if delta > 0.3:
        return "up"
    if delta < -0.3:
        return "down"
    return "flat"


def kpis(filters: DashboardFilters | None = None) -> list[KPI]:
    metrics: list[MetricName] = [
        "active_members",
        "points_redeemed",
        "tier_upgrades",
        "partner_contribution",
        "benefit_usage",
        "conversion_rate",
        "churn_risk",
        "loyalty_revenue",
    ]
    current_rows = filtered_rows(filters)
    previous_rows = filtered_rows(previous_period_filters(filters))

    result = []
    for metric in metrics:
        current = aggregate(current_rows, metric)
        previous = aggregate(previous_rows, metric)
        delta = delta_percent(current, previous)
        note = executive_note(metric, current, delta)
        result.append(
            KPI(
                key=metric,
                label=METRIC_LABELS[metric],
                value=current,
                unit=METRIC_UNITS[metric],
                previous_value=previous,
                delta_percent=delta,
                direction=direction(delta),
                executive_note=note,
            )
        )
    return result


def executive_note(metric: MetricName, value: float, delta: float) -> str:
    label = METRIC_LABELS[metric].lower()
    if metric in {"churn_risk"}:
        if delta > 0:
            return f"{label.capitalize()} increased {abs(delta)}%, requiring retention follow-up."
        return f"{label.capitalize()} improved {abs(delta)}%, reducing immediate retention pressure."
    if delta < 0:
        return f"{label.capitalize()} is down {abs(delta)}%, with the largest movement visible in breakdowns."
    if delta > 0:
        return f"{label.capitalize()} is up {delta}%, signaling positive loyalty momentum."
    return f"{label.capitalize()} is essentially flat versus the comparison period."


def trend(metric: MetricName, filters: DashboardFilters | None = None) -> list[TrendPoint]:
    current = filtered_rows(filters)
    previous = filtered_rows(previous_period_filters(filters))
    current_by_week = aggregate_by_week(current, metric)
    previous_by_week = aggregate_by_week(previous, metric)
    previous_values = list(previous_by_week.values())

    points: list[TrendPoint] = []
    for index, (period, value) in enumerate(sorted(current_by_week.items())):
        prev = previous_values[index] if index < len(previous_values) else 0
        points.append(TrendPoint(period=period, value=value, previous_value=prev))
    return points


def aggregate_by_week(rows: list[dict], metric: MetricName) -> dict[date, float]:
    grouped: dict[date, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[row["week_start"]].append(row)
    return {period: aggregate(group_rows, metric) for period, group_rows in grouped.items()}


def breakdown(
    metric: MetricName,
    dimension: DimensionName,
    filters: DashboardFilters | None = None,
) -> list[BreakdownRow]:
    current = grouped_aggregate(filtered_rows(filters), metric, dimension)
    previous = grouped_aggregate(filtered_rows(previous_period_filters(filters)), metric, dimension)
    rows = []
    for name, value in current.items():
        prev = previous.get(name, 0)
        rows.append(
            BreakdownRow(
                dimension=name,
                value=value,
                previous_value=prev,
                delta_percent=delta_percent(value, prev),
            )
        )
    return sorted(rows, key=lambda row: row.delta_percent)


def grouped_aggregate(rows: list[dict], metric: MetricName, dimension: DimensionName) -> dict[str, float]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[str(row[dimension])].append(row)
    return {name: aggregate(group_rows, metric) for name, group_rows in grouped.items()}


def largest_decline(metric: MetricName, dimension: DimensionName, filters: DashboardFilters) -> BreakdownRow | None:
    rows = breakdown(metric, dimension, filters)
    return rows[0] if rows else None


def top_positive_driver(metric: MetricName, dimension: DimensionName, filters: DashboardFilters) -> BreakdownRow | None:
    rows = breakdown(metric, dimension, filters)
    return rows[-1] if rows else None


def anomalies(filters: DashboardFilters | None = None) -> list[Anomaly]:
    watched: list[tuple[MetricName, DimensionName]] = [
        ("bookings", "region"),
        ("conversion_rate", "region"),
        ("benefit_usage", "segment"),
        ("churn_risk", "segment"),
        ("partner_contribution", "product"),
    ]
    findings: list[Anomaly] = []

    for metric, dimension in watched:
        for row in breakdown(metric, dimension, filters):
            impact = anomaly_impact(metric, row.delta_percent)
            if abs(row.delta_percent) < 4.5:
                continue
            findings.append(
                Anomaly(
                    metric=metric,
                    dimension=dimension,
                    segment=row.dimension,
                    delta_percent=row.delta_percent,
                    severity=severity(abs(row.delta_percent)),
                    narrative=anomaly_narrative(metric, row, impact),
                    recommended_action=recommended_action(metric, row.dimension, impact),
                )
            )

    return sorted(findings, key=lambda item: severity_rank(item.severity), reverse=True)[:6]


def explain_chart(
    metric: MetricName,
    dimension: DimensionName,
    filters: DashboardFilters | None = None,
) -> ChartExplanation:
    trend_points = trend(metric, filters)
    drivers = breakdown(metric, dimension, filters)[:4]
    latest = trend_points[-1] if trend_points else None
    total_delta = delta_percent(latest.value, latest.previous_value) if latest else 0
    weakest = drivers[0] if drivers else None
    strongest = drivers[-1] if drivers else None

    headline = f"{METRIC_LABELS[metric]} is {direction(total_delta)} {abs(total_delta)}% in the latest week."
    explanation = (
        f"The chart shows {METRIC_LABELS[metric].lower()} versus the comparison period. "
        f"{weakest.dimension if weakest else 'The weakest cohort'} is the largest drag at "
        f"{weakest.delta_percent if weakest else 0}%, while "
        f"{strongest.dimension if strongest else 'the strongest cohort'} is contributing "
        f"{strongest.delta_percent if strongest else 0}%."
    )

    return ChartExplanation(
        metric=metric,
        dimension=dimension,
        headline=headline,
        explanation=explanation,
        drivers=drivers,
        recommended_actions=[
            recommended_action(metric, weakest.dimension, "negative") if weakest else "Review the weakest cohort.",
            "Compare the same cut by product and segment before changing offers.",
            "Turn the explanation into a saved view for the weekly business review.",
        ],
    )


def severity(delta_abs: float) -> str:
    if delta_abs >= 12:
        return "high"
    if delta_abs >= 7:
        return "medium"
    return "low"


def severity_rank(value: str) -> int:
    return {"low": 1, "medium": 2, "high": 3}[value]


def anomaly_impact(metric: MetricName, delta: float) -> str:
    if metric == "churn_risk":
        return "negative" if delta > 0 else "positive"
    return "negative" if delta < 0 else "positive"


def anomaly_narrative(metric: MetricName, row: BreakdownRow, impact: str) -> str:
    movement = "increased" if row.delta_percent > 0 else "declined"
    consequence = "risk" if impact == "negative" else "opportunity"
    return (
        f"{METRIC_LABELS[metric]} {movement} {abs(row.delta_percent)}% for {row.dimension}, "
        f"creating a {consequence} versus the previous period."
    )


def recommended_action(metric: MetricName, segment: str, impact: str = "negative") -> str:
    if metric == "conversion_rate":
        return f"Review {segment} funnel steps, fare competitiveness, and redemption error rates."
    if metric == "bookings":
        return f"Pair {segment} demand recovery offers with channel and schedule diagnostics."
    if metric == "benefit_usage":
        return f"Trigger benefit education and elite-service nudges for {segment} members."
    if metric == "churn_risk":
        return f"Prioritize retention outreach for {segment} members with low recent engagement."
    if metric == "partner_contribution":
        if impact == "positive":
            return f"Expand co-funded placements where {segment} is outperforming."
        return f"Audit partner offer availability and placement for {segment}."
    return f"Investigate {segment} movement before the next leadership review."
