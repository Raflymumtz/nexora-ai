def _register_and_get_org(client):
    token = client.post("/api/v1/auth/register", json={
        "email": "owner@example.com",
        "password": "supersecret123",
        "full_name": "Org Owner",
        "organization_name": "Analytics Co",
    }).json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}
    org_id = client.get("/api/v1/organizations", headers=headers).json()[0]["id"]
    return headers, org_id


def test_overview_on_empty_organization(client):
    headers, org_id = _register_and_get_org(client)

    response = client.get(
        f"/api/v1/analytics/overview?organization_id={org_id}",
        headers=headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total_conversations"] == 0
    assert body["ai_resolution_rate"] == 0
    assert body["csat"] == 0


def test_timeseries_on_empty_organization(client):
    headers, org_id = _register_and_get_org(client)

    response = client.get(
        f"/api/v1/analytics/timeseries?organization_id={org_id}&days=30",
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json()["series"] == []


def test_analytics_requires_authentication(client):
    response = client.get("/api/v1/analytics/overview?organization_id=00000000-0000-0000-0000-000000000000")
    assert response.status_code in (401, 403)
