from app.models import DashboardFilters, Region, Segment
from app.services.analytics import anomalies, breakdown, explain_chart, kpis, trend


def test_kpis_include_executive_scorecard_metrics():
    result = kpis(DashboardFilters(region=Region.emea, segment=Segment.enterprise))
    keys = {item.key for item in result}

    assert "active_members" in keys
    assert "loyalty_revenue" in keys
    assert "churn_risk" in keys


def test_trend_points_are_sorted_by_period():
    result = trend("points_redeemed", DashboardFilters(region=Region.americas))

    assert len(result) > 2
    assert [point.period for point in result] == sorted(point.period for point in result)


def test_breakdown_surfaces_declining_region():
    result = breakdown("conversion_rate", "region", DashboardFilters())

    assert result[0].delta_percent <= result[-1].delta_percent
    assert result[0].dimension in {"Americas", "EMEA", "APAC", "Latin America"}


def test_anomalies_include_narrative_and_actions():
    result = anomalies(DashboardFilters())

    assert result
    assert result[0].narrative
    assert result[0].recommended_action


def test_chart_explanation_returns_drivers():
    result = explain_chart("conversion_rate", "region", DashboardFilters())

    assert result.metric == "conversion_rate"
    assert result.dimension == "region"
    assert result.drivers
