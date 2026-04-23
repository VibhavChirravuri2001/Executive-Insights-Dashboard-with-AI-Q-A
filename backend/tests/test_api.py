from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_anomalies_endpoint_filters_partner_role():
    response = client.get("/api/anomalies", headers={"x-user-role": "partner"})

    assert response.status_code == 200
    for item in response.json():
        assert item["dimension"] in {"product", "tier"}
        assert item["metric"] in {
            "partner_contribution",
            "benefit_usage",
            "points_redeemed",
            "conversion_rate",
        }


def test_partner_cannot_access_weekly_brief():
    response = client.get("/api/briefs/weekly", headers={"x-user-role": "partner"})

    assert response.status_code == 403


def test_explain_endpoint_returns_chart_explanation():
    response = client.get("/api/explain/conversion_rate?dimension=region")

    assert response.status_code == 200
    payload = response.json()
    assert payload["headline"]
    assert payload["drivers"]
