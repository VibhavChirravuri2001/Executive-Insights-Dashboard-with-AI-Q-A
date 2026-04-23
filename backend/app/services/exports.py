import csv
import io
from datetime import UTC, datetime

from app.models import DashboardFilters, MetricName
from app.services.analytics import trend
from app.services.summaries import build_summary


def trend_csv(metric: MetricName, filters: DashboardFilters | None = None) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=["period", "value", "previous_value"])
    writer.writeheader()
    for point in trend(metric, filters):
        writer.writerow(
            {
                "period": point.period.isoformat(),
                "value": point.value,
                "previous_value": point.previous_value,
            }
        )
    return buffer.getvalue()


def board_summary_text(filters: DashboardFilters | None = None) -> str:
    summary = build_summary(filters)
    sections = [
        "Loyalty Performance Board Summary",
        f"Generated: {datetime.now(UTC).isoformat(timespec='seconds')}",
        "",
        f"Headline: {summary.headline}",
        "",
        "Highlights:",
        *[f"- {item}" for item in summary.highlights],
        "",
        "Risks:",
        *[f"- {item}" for item in summary.risks],
        "",
        "Recommended actions:",
        *[f"- {item}" for item in summary.recommended_actions],
    ]
    return "\n".join(sections)
