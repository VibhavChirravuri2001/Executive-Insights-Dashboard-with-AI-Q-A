import pytest

from app.models import AskRequest, DashboardFilters, Role, Segment
from app.services.qna import answer_question
from app.services.sql_guard import validate_select_template


def test_qna_routes_booking_drop_to_guarded_template():
    response = answer_question(
        AskRequest(
            question="Why did bookings drop last week?",
            filters=DashboardFilters(segment=Segment.enterprise),
            role=Role.executive,
        )
    )

    assert response.intent == "bookings_drop_root_cause"
    assert response.sql_template.lower().startswith("select ")
    assert "drop" not in response.sql_template.lower()
    assert response.rows


def test_partner_role_cannot_group_by_region():
    with pytest.raises(PermissionError):
        answer_question(
            AskRequest(
                question="Which region had the worst conversion decline?",
                filters=DashboardFilters(),
                role=Role.partner,
            )
        )


def test_sql_guard_rejects_non_select():
    with pytest.raises(ValueError):
        validate_select_template("DROP TABLE loyalty_weekly_metrics;")
