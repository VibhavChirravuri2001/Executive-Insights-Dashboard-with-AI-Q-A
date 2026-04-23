from fastapi import APIRouter, Depends, Response

from app.models import DashboardFilters, MetricName
from app.services.auth import assert_metric_allowed, get_role
from app.services.exports import board_summary_text, trend_csv

router = APIRouter()


@router.get("/exports/trend/{metric}.csv")
def export_trend_csv(
    metric: MetricName,
    filters: DashboardFilters = Depends(),
    role=Depends(get_role),
):
    assert_metric_allowed(role, metric)
    content = trend_csv(metric, filters)
    return Response(
        content=content,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{metric}-trend.csv"'},
    )


@router.get("/exports/board-summary.pdf")
def export_board_summary(filters: DashboardFilters = Depends(), role=Depends(get_role)):
    # MVP returns a print-ready text artifact with a PDF media type until a renderer is added.
    content = board_summary_text(filters)
    return Response(
        content=content,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="loyalty-board-summary.pdf"'},
    )
