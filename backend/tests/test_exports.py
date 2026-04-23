from app.services.exports import board_summary_text, trend_csv


def test_trend_csv_has_expected_header():
    content = trend_csv("loyalty_revenue")

    assert content.startswith("period,value,previous_value")


def test_board_summary_contains_action_sections():
    content = board_summary_text()

    assert "Loyalty Performance Board Summary" in content
    assert "Recommended actions:" in content
