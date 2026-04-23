from fastapi import APIRouter, Depends, HTTPException, Query

from app.data import SEED_ROWS
from app.models import DashboardFilters, DimensionName, MetricName, Product, Region, Role, Segment
from app.services.analytics import anomalies, breakdown, default_filters, explain_chart, kpis, trend
from app.services.auth import ROLE_DIMENSIONS, ROLE_METRICS, assert_dimension_allowed, assert_metric_allowed, get_role
from app.services.summaries import build_summary, build_weekly_brief

router = APIRouter()


@router.get("/filters")
def filter_options() -> dict[str, list[str]]:
    return {
        "regions": [item.value for item in Region],
        "products": [item.value for item in Product],
        "segments": [item.value for item in Segment],
        "date_range": [
            min(row["week_start"] for row in SEED_ROWS).isoformat(),
            max(row["week_start"] for row in SEED_ROWS).isoformat(),
        ],
    }


@router.get("/kpis")
def get_kpis(
    filters: DashboardFilters = Depends(),
    role=Depends(get_role),
):
    return [item for item in kpis(default_filters(filters)) if item.key in ROLE_METRICS[role]]


@router.get("/trends/{metric}")
def get_trend(
    metric: MetricName,
    filters: DashboardFilters = Depends(),
    role=Depends(get_role),
):
    assert_metric_allowed(role, metric)
    return trend(metric, default_filters(filters))


@router.get("/breakdowns/{metric}")
def get_breakdown(
    metric: MetricName,
    dimension: DimensionName = Query(default="region"),
    filters: DashboardFilters = Depends(),
    role=Depends(get_role),
):
    assert_metric_allowed(role, metric)
    assert_dimension_allowed(role, dimension)
    return breakdown(metric, dimension, default_filters(filters))


@router.get("/summary")
def executive_summary(filters: DashboardFilters = Depends(), role=Depends(get_role)):
    if role == Role.partner:
        raise HTTPException(status_code=403, detail="Partner role cannot access executive summary")
    return build_summary(default_filters(filters))


@router.get("/anomalies")
def get_anomalies(filters: DashboardFilters = Depends(), role=Depends(get_role)):
    return [
        item
        for item in anomalies(default_filters(filters))
        if item.metric in ROLE_METRICS[role] and item.dimension in ROLE_DIMENSIONS[role]
    ]


@router.get("/explain/{metric}")
def explain_metric_chart(
    metric: MetricName,
    dimension: DimensionName = Query(default="region"),
    filters: DashboardFilters = Depends(),
    role=Depends(get_role),
):
    assert_metric_allowed(role, metric)
    assert_dimension_allowed(role, dimension)
    return explain_chart(metric, dimension, default_filters(filters))


@router.get("/briefs/weekly")
def weekly_brief(filters: DashboardFilters = Depends(), role=Depends(get_role)):
    if role == Role.partner:
        raise HTTPException(status_code=403, detail="Partner role cannot access weekly brief")
    return build_weekly_brief(default_filters(filters))
