def test_finding_can_be_triaged_with_analyst_note(client) -> None:
    ingest_response = client.post(
        "/api/v1/ingestion/simulate",
        json={
            "source_name": "manual_import",
            "content": "corp.example credential leak",
            "content_type": "text/plain",
        },
    )
    assert ingest_response.status_code == 200
    finding_id = ingest_response.json()["finding_ids"][0]

    update_response = client.patch(
        f"/api/v1/findings/{finding_id}",
        json={
            "status": "investigating",
            "analyst_note": "Assigned to identity response workflow.",
        },
    )
    assert update_response.status_code == 200
    payload = update_response.json()
    assert payload["status"] == "investigating"
    assert payload["analyst_note"] == "Assigned to identity response workflow."
    assert payload["reviewed_at"] is not None


def test_suppression_rule_auto_suppresses_and_skips_alerts(client) -> None:
    create_rule = client.post(
        "/api/v1/suppression-rules",
        json={
            "name": "Suppress test host",
            "field_name": "content",
            "match_type": "contains",
            "pattern": "ignore-me.example",
            "reason": "Known test noise",
            "enabled": True,
        },
    )
    assert create_rule.status_code == 200

    ingest_response = client.post(
        "/api/v1/ingestion/simulate",
        json={
            "source_name": "manual_import",
            "content": "ignore-me.example chatter",
            "content_type": "text/plain",
        },
    )
    assert ingest_response.status_code == 200
    finding_id = ingest_response.json()["finding_ids"][0]

    detail_response = client.get(f"/api/v1/findings/{finding_id}")
    assert detail_response.status_code == 200
    detail = detail_response.json()
    assert detail["status"] == "suppressed"
    assert "Auto-suppressed during ingestion" in detail["analyst_note"]

    alerts_response = client.get("/api/v1/alerts")
    assert alerts_response.status_code == 200
    assert alerts_response.json() == []


def test_disabled_source_cannot_be_run(client) -> None:
    source_response = client.post(
        "/api/v1/sources",
        json={
            "preset_key": "alienvault_otx",
            "name": "AlienVault OTX",
            "category": "threat_intel",
            "description": "OTX",
            "endpoint_url": "https://otx.alienvault.com/api/v1",
            "auth_type": "api_key",
            "secret_value": None,
            "enabled": True,
        },
    )
    assert source_response.status_code == 200
    source_id = source_response.json()["id"]

    disable_response = client.patch(
        f"/api/v1/sources/{source_id}",
        json={"enabled": False},
    )
    assert disable_response.status_code == 200
    assert disable_response.json()["enabled"] is False

    run_response = client.post(
        f"/api/v1/sources/{source_id}/run",
        json={"indicator": "example.com"},
    )
    assert run_response.status_code == 400
    assert run_response.json()["detail"] == "Source is disabled"


def test_due_source_run_executes_scheduled_sources(client, monkeypatch) -> None:
    source_response = client.post(
        "/api/v1/sources",
        json={
            "preset_key": "alienvault_otx",
            "name": "AlienVault OTX",
            "category": "threat_intel",
            "description": "OTX",
            "endpoint_url": "https://otx.alienvault.com/api/v1",
            "auth_type": "api_key",
            "secret_value": None,
            "enabled": True,
        },
    )
    assert source_response.status_code == 200
    source_id = source_response.json()["id"]

    update_response = client.patch(
        f"/api/v1/sources/{source_id}",
        json={
            "enabled": True,
            "default_indicator": "example.com",
            "schedule_minutes": 15,
        },
    )
    assert update_response.status_code == 200
    assert update_response.json()["schedule_minutes"] == 15
    assert update_response.json()["default_indicator"] == "example.com"

    from app.services.source_runner import SourceRunnerService

    monkeypatch.setattr(
        SourceRunnerService,
        "_fetch_records",
        lambda self, source, indicator: [
            {
                "title": f"Scheduled result for {indicator}",
                "summary": f"Scheduled summary for {indicator}",
                "url": "https://example.com",
            }
        ],
    )

    due_response = client.post("/api/v1/sources/run-due", json={})
    assert due_response.status_code == 200
    payload = due_response.json()
    assert payload["attempted"] == 1
    assert payload["succeeded"] == 1
    assert payload["failed"] == 0
    assert payload["finding_count"] == 1

    sources_response = client.get("/api/v1/sources")
    assert sources_response.status_code == 200
    updated_source = next(item for item in sources_response.json() if item["id"] == source_id)
    assert updated_source["last_run_status"] == "success"
    assert updated_source["next_run_at"] is not None


def test_failed_source_run_records_failure_timestamp(client) -> None:
    source_response = client.post(
        "/api/v1/sources",
        json={
            "preset_key": "alienvault_otx",
            "name": "AlienVault OTX",
            "category": "threat_intel",
            "description": "OTX",
            "endpoint_url": "https://otx.alienvault.com/api/v1",
            "auth_type": "api_key",
            "secret_value": None,
            "enabled": True,
        },
    )
    assert source_response.status_code == 200
    source_id = source_response.json()["id"]

    run_response = client.post(
        f"/api/v1/sources/{source_id}/run",
        json={"indicator": ""},
    )
    assert run_response.status_code == 400

    sources_response = client.get("/api/v1/sources")
    assert sources_response.status_code == 200
    updated_source = next(item for item in sources_response.json() if item["id"] == source_id)
    assert updated_source["last_run_status"] == "failed"
    assert updated_source["last_failure_at"] is not None


def test_osint_enrichment_extracts_darkweb_artifacts(client) -> None:
    content = (
        "Actor contact @arsk_operator posted "
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.onion "
        "and wallet bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kg3g4ty"
    )
    ingest_response = client.post(
        "/api/v1/ingestion/simulate",
        json={
            "source_name": "manual_import",
            "content": content,
            "content_type": "text/plain",
        },
    )
    assert ingest_response.status_code == 200
    finding_id = ingest_response.json()["finding_ids"][0]

    detail_response = client.get(f"/api/v1/findings/{finding_id}")
    assert detail_response.status_code == 200
    detail = detail_response.json()
    observable_types = {item["type"] for item in detail["observables"]}

    assert detail["finding_type"] == "darkweb_reference"
    assert "onion" in observable_types
    assert "telegram" in observable_types
    assert "bitcoin_wallet" in observable_types


def test_correlation_links_repeated_observables_across_findings(client) -> None:
    shared_onion = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb.onion"
    first_response = client.post(
        "/api/v1/ingestion/simulate",
        json={
            "source_name": "manual_import",
            "content": f"first mention {shared_onion} @pivot_actor",
            "content_type": "text/plain",
        },
    )
    assert first_response.status_code == 200

    second_response = client.post(
        "/api/v1/ingestion/simulate",
        json={
            "source_name": "manual_import",
            "content": f"second mention {shared_onion} @pivot_actor",
            "content_type": "text/plain",
        },
    )
    assert second_response.status_code == 200
    second_id = second_response.json()["finding_ids"][0]

    detail_response = client.get(f"/api/v1/findings/{second_id}")
    assert detail_response.status_code == 200
    detail = detail_response.json()

    onion_correlation = next(
        item for item in detail["correlations"] if item["type"] == "onion" and item["value"] == shared_onion
    )
    assert onion_correlation["finding_count"] == 2
    assert len(onion_correlation["related_finding_ids"]) == 1


def test_monitoring_profile_seeds_watchlist_entry(client) -> None:
    profile_response = client.post(
        "/api/v1/monitoring-profiles",
        json={
            "name": "Brand profile",
            "artifact_type": "domain",
            "pattern": "corp.example",
            "cadence_minutes": 30,
            "notes": "Primary corporate domain",
            "enabled": True,
        },
    )
    assert profile_response.status_code == 200
    payload = profile_response.json()
    assert payload["artifact_type"] == "domain"
    assert payload["pattern"] == "corp.example"

    watchlist_response = client.get("/api/v1/watchlist")
    assert watchlist_response.status_code == 200
    watchlist_items = watchlist_response.json()
    created_item = next(item for item in watchlist_items if item["asset_value"] == "corp.example")
    assert created_item["label"] == "Brand profile"


def test_actor_profiles_aggregate_repeated_artifacts(client) -> None:
    shared_handle = "@same_actor"
    shared_wallet = "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kg3g4ty"

    first = client.post(
        "/api/v1/ingestion/simulate",
        json={
            "source_name": "manual_import",
            "content": f"{shared_handle} {shared_wallet}",
            "content_type": "text/plain",
        },
    )
    second = client.post(
        "/api/v1/ingestion/simulate",
        json={
            "source_name": "manual_import",
            "content": f"{shared_handle} another note {shared_wallet}",
            "content_type": "text/plain",
        },
    )
    assert first.status_code == 200
    assert second.status_code == 200

    actors_response = client.get("/api/v1/actors")
    assert actors_response.status_code == 200
    profiles = actors_response.json()
    telegram_profile = next(item for item in profiles if item["primary_type"] == "telegram")
    artifact_types = {artifact["type"] for artifact in telegram_profile["artifacts"]}

    assert telegram_profile["finding_count"] == 2
    assert "telegram" in artifact_types
    assert "bitcoin_wallet" in artifact_types


def test_investigation_workspace_can_be_created_and_updated(client) -> None:
    ingest_response = client.post(
        "/api/v1/ingestion/simulate",
        json={
            "source_name": "manual_import",
            "content": "linked finding for investigation",
            "content_type": "text/plain",
        },
    )
    assert ingest_response.status_code == 200
    linked_finding_id = ingest_response.json()["finding_ids"][0]

    create_response = client.post(
        "/api/v1/investigations",
        json={
            "title": "Onion extortion lead",
            "target": "cccccccccccccccccccccccccccccccccccccccccccccccccccccccc.onion",
            "hypothesis": "Possible reuse of known extortion infrastructure.",
            "notes": "Initial lead from manual ingestion.",
            "related_finding_ids": [linked_finding_id],
            "status": "active",
        },
    )
    assert create_response.status_code == 200
    investigation_id = create_response.json()["id"]

    update_response = client.patch(
        f"/api/v1/investigations/{investigation_id}",
        json={
            "hypothesis": "Confirmed overlap with existing actor artifacts.",
            "notes": "Linked onion and Telegram handle.",
            "related_finding_ids": [linked_finding_id],
            "status": "paused",
        },
    )
    assert update_response.status_code == 200
    payload = update_response.json()
    assert payload["status"] == "paused"
    assert payload["hypothesis"] == "Confirmed overlap with existing actor artifacts."
    assert payload["related_finding_ids"] == [linked_finding_id]

    list_response = client.get("/api/v1/investigations")
    assert list_response.status_code == 200
    items = list_response.json()
    created = next(item for item in items if item["id"] == investigation_id)
    assert created["target"] == "cccccccccccccccccccccccccccccccccccccccccccccccccccccccc.onion"
    assert created["related_finding_ids"] == [linked_finding_id]


def test_finding_can_be_linked_to_investigation_by_endpoint(client) -> None:
    finding_response = client.post(
        "/api/v1/ingestion/simulate",
        json={
            "source_name": "manual_import",
            "content": "direct linkable finding",
            "content_type": "text/plain",
        },
    )
    assert finding_response.status_code == 200
    finding_id = finding_response.json()["finding_ids"][0]

    investigation_response = client.post(
        "/api/v1/investigations",
        json={
            "title": "Link test",
            "target": "test target",
            "hypothesis": "",
            "notes": "",
            "status": "active",
        },
    )
    assert investigation_response.status_code == 200
    investigation_id = investigation_response.json()["id"]

    link_response = client.post(
        f"/api/v1/investigations/{investigation_id}/link-finding/{finding_id}"
    )
    assert link_response.status_code == 200
    assert link_response.json()["related_finding_ids"] == [finding_id]
