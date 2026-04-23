from app.models import DashboardFilters, ExecutiveSummary, WeeklyBrief
from app.services.analytics import anomalies, breakdown, default_filters, kpis, largest_decline, top_positive_driver


def build_summary(filters: DashboardFilters | None = None) -> ExecutiveSummary:
    scorecard = kpis(filters)
    revenue = next(item for item in scorecard if item.key == "loyalty_revenue")
    churn = next(item for item in scorecard if item.key == "churn_risk")
    points = next(item for item in scorecard if item.key == "points_redeemed")
    weak_region = largest_decline("bookings", "region", filters or DashboardFilters())
    strong_product = top_positive_driver("partner_contribution", "product", filters or DashboardFilters())
    conversion_rows = breakdown("conversion_rate", "region", filters)
    worst_conversion = conversion_rows[0] if conversion_rows else None

    return ExecutiveSummary(
        headline=(
            f"Loyalty revenue is {revenue.direction} {abs(revenue.delta_percent)}% "
            "versus the previous period, with partner and redemption signals driving the story."
        ),
        highlights=[
            f"Points redeemed reached {points.value:,.0f}, {points.direction} {abs(points.delta_percent)}%.",
            (
                f"{strong_product.dimension if strong_product else 'Partner products'} is the strongest "
                "partner contribution driver."
            ),
            f"Churn risk is {churn.value:.2%}, {churn.direction} {abs(churn.delta_percent)}%.",
        ],
        risks=[
            (
                f"{weak_region.dimension if weak_region else 'A filtered region'} shows the weakest bookings "
                "movement versus the comparison period."
            ),
            (
                f"{worst_conversion.dimension if worst_conversion else 'One region'} has the lowest conversion "
                "trend and should be reviewed for funnel friction."
            ),
        ],
        recommended_actions=[
            "Launch targeted retention outreach for high-value members with declining benefit usage.",
            "Review EMEA and Latin America conversion paths for redemption friction and fare competitiveness.",
            "Use partner-funded offers to protect loyalty revenue while bookings recover.",
        ],
    )


def build_weekly_brief(filters: DashboardFilters | None = None) -> WeeklyBrief:
    effective = default_filters(filters)
    summary = build_summary(effective)
    findings = anomalies(effective)
    scorecard = kpis(effective)
    wins = [item.executive_note for item in scorecard if item.direction == "up"][:3]
    risks = summary.risks + [item.narrative for item in findings if item.severity != "low"][:2]

    return WeeklyBrief(
        title="Weekly Loyalty Performance Brief",
        period_start=effective.start_date,
        period_end=effective.end_date,
        narrative=summary.headline,
        wins=wins or summary.highlights[:2],
        risks=risks[:4],
        recommended_actions=summary.recommended_actions,
        anomalies=findings,
    )
