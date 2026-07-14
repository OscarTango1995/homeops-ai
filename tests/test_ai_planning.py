from app.ai.extraction.planning import MaintenancePlan, MaintenanceTaskSuggestion


def _fake_plan() -> MaintenancePlan:
    return MaintenancePlan(
        tasks=[
            MaintenanceTaskSuggestion(
                maintenance_type="Filter replacement",
                description="Replace the water filter.",
                interval_days=180,
                next_due_date="2027-01-01",
            ),
            MaintenanceTaskSuggestion(
                maintenance_type="Coil cleaning",
                description="Clean the condenser coils.",
                interval_days=365,
                next_due_date="2027-06-01",
            ),
        ]
    )


def test_generate_plan_creates_maintenance_records(
    client, auth_headers, appliance_id, monkeypatch
):
    monkeypatch.setattr(
        "app.services.maintenance_plan_service.generate_maintenance_plan",
        lambda **kwargs: _fake_plan(),
    )

    response = client.post(
        f"/api/v1/appliances/{appliance_id}/maintenance-records/generate-plan",
        headers=auth_headers,
    )
    assert response.status_code == 201
    records = response.json()["records"]
    assert len(records) == 2
    assert {r["maintenance_type"] for r in records} == {"Filter replacement", "Coil cleaning"}

    listed = client.get(
        f"/api/v1/appliances/{appliance_id}/maintenance-records", headers=auth_headers
    ).json()
    assert len(listed) == 2


def test_generate_plan_404_for_unowned_appliance(client, auth_headers, monkeypatch):
    monkeypatch.setattr(
        "app.services.maintenance_plan_service.generate_maintenance_plan",
        lambda **kwargs: _fake_plan(),
    )
    fake_id = "00000000-0000-0000-0000-000000000000"
    response = client.post(
        f"/api/v1/appliances/{fake_id}/maintenance-records/generate-plan",
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_generate_plan_maps_ai_failure_to_502(client, auth_headers, appliance_id, monkeypatch):
    def _raise(**kwargs):
        raise RuntimeError("upstream boom")

    monkeypatch.setattr(
        "app.services.maintenance_plan_service.generate_maintenance_plan", _raise
    )
    response = client.post(
        f"/api/v1/appliances/{appliance_id}/maintenance-records/generate-plan",
        headers=auth_headers,
    )
    assert response.status_code == 502
