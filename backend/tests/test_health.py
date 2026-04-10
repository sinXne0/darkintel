def test_healthz(client) -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_system_health(client) -> None:
    response = client.get("/api/v1/system/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["database"] == "ok"


def test_manual_ingestion_creates_findings(client) -> None:
    response = client.post(
        "/api/v1/ingestion/simulate",
        json={
            "source_name": "manual_import",
            "content": "alice@example.com leaked\nexample.org mention",
            "content_type": "text/plain",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["finding_count"] == 2
    assert len(payload["finding_ids"]) == 2

    findings_response = client.get("/api/v1/findings")
    assert findings_response.status_code == 200
    findings = findings_response.json()
    assert len(findings) >= 2

    alerts_response = client.get("/api/v1/alerts")
    assert alerts_response.status_code == 200
    alerts = alerts_response.json()
    assert len(alerts) >= 4


def test_html_ingestion_rejects_invalid_url(client) -> None:
    response = client.post(
        "/api/v1/ingestion/html",
        json={"url": "not-a-url"},
    )
    assert response.status_code == 422


def test_upload_requires_file(client) -> None:
    response = client.post(
        "/api/v1/ingestion/upload",
        data={"source_name": "manual_upload"},
    )
    assert response.status_code == 422
