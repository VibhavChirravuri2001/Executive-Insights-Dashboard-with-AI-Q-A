from fastapi import APIRouter, Depends, Query

from app.data import SEED_ROWS
from app.models import DashboardFilters, DimensionName, MetricName, Product, Region, Segment
from app.services.analytics import breakdown, default_filters, kpis, trend
from app.services.auth import assert_dimension_allowed, assert_metric_allowed, get_role
from app.services.summaries import build_summary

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
    return kpis(default_filters(filters))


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
    return build_summary(default_filters(filters))
