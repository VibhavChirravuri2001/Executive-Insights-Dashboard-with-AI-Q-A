from fastapi import Header, HTTPException

from app.models import DimensionName, MetricName, Role

ROLE_METRICS: dict[Role, set[MetricName]] = {
    Role.executive: {
        "active_members",
        "bookings",
        "points_redeemed",
        "tier_upgrades",
        "partner_contribution",
        "benefit_usage",
        "conversion_rate",
        "churn_risk",
        "loyalty_revenue",
    },
    Role.analyst: {
        "active_members",
        "bookings",
        "points_redeemed",
        "tier_upgrades",
        "partner_contribution",
        "benefit_usage",
        "conversion_rate",
        "churn_risk",
        "loyalty_revenue",
    },
    Role.partner: {
        "partner_contribution",
        "benefit_usage",
        "points_redeemed",
        "conversion_rate",
    },
}

ROLE_DIMENSIONS: dict[Role, set[DimensionName]] = {
    Role.executive: {"region", "product", "segment", "tier"},
    Role.analyst: {"region", "product", "segment", "tier"},
    Role.partner: {"product", "tier"},
}


def get_role(x_user_role: str = Header(default=Role.executive.value)) -> Role:
    try:
        return Role(x_user_role)
    except ValueError as exc:
        raise HTTPException(status_code=403, detail="Unsupported role") from exc


def assert_metric_allowed(role: Role, metric: MetricName) -> None:
    if metric not in ROLE_METRICS[role]:
        raise HTTPException(status_code=403, detail=f"{role.value} role cannot access {metric}")


def assert_dimension_allowed(role: Role, dimension: DimensionName) -> None:
    if dimension not in ROLE_DIMENSIONS[role]:
        raise HTTPException(status_code=403, detail=f"{role.value} role cannot group by {dimension}")
