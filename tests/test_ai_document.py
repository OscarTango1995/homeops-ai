from app.ai.extraction.document import DocumentExtraction


def _fake_extraction() -> DocumentExtraction:
    return DocumentExtraction(
        document_type="receipt",
        brand="Whirlpool",
        model_number="WRF555SDFZ",
        purchase_date="2025-03-10",
        warranty_expiration_date="2027-03-10",
        summary="A receipt for a Whirlpool fridge.",
    )


def test_upload_manual_returns_202_immediately(client, auth_headers, appliance_id, monkeypatch):
    monkeypatch.setattr(
        "app.services.document_ai_service.ingest_and_extract",
        lambda *args, **kwargs: _fake_extraction(),
    )

    response = client.post(
        f"/api/v1/appliances/{appliance_id}/manuals/upload",
        headers=auth_headers,
        files={"file": ("receipt.pdf", b"%PDF-1.4 fake content", "application/pdf")},
    )
    assert response.status_code == 202
    assert response.json()["ingestion_status"] == "pending"


def test_background_ingestion_completes_and_backfills_appliance(
    client, auth_headers, appliance_id, TestSessionLocal, monkeypatch
):
    # process_manual_ingestion runs as a BackgroundTask with its own DB session --
    # point that session factory at the same in-memory test DB instead of prod Postgres.
    monkeypatch.setattr("app.services.document_ai_service.SessionLocal", TestSessionLocal)
    monkeypatch.setattr(
        "app.services.document_ai_service.ingest_and_extract",
        lambda *args, **kwargs: _fake_extraction(),
    )

    upload = client.post(
        f"/api/v1/appliances/{appliance_id}/manuals/upload",
        headers=auth_headers,
        files={"file": ("receipt.pdf", b"%PDF-1.4 fake content", "application/pdf")},
    ).json()

    status_response = client.get(
        f"/api/v1/manuals/{upload['id']}/ingestion-status", headers=auth_headers
    )
    assert status_response.status_code == 200
    body = status_response.json()
    assert body["ingestion_status"] == "complete"
    assert body["extracted_facts"]["brand"] == "Whirlpool"
    assert body["extracted_facts"]["appliance_fields_updated"] == [
        "purchase_date",
        "warranty_expiration_date",
    ]

    appliance = client.get(f"/api/v1/appliances/{appliance_id}", headers=auth_headers).json()
    assert appliance["purchase_date"] is not None
    assert appliance["warranty_expiration_date"] is not None


def test_background_ingestion_failure_marks_status_failed(
    client, auth_headers, appliance_id, TestSessionLocal, monkeypatch
):
    monkeypatch.setattr("app.services.document_ai_service.SessionLocal", TestSessionLocal)

    def _raise(*args, **kwargs):
        raise ValueError("PDF has no extractable text; upload a photo of the document instead")

    monkeypatch.setattr("app.services.document_ai_service.ingest_and_extract", _raise)

    upload = client.post(
        f"/api/v1/appliances/{appliance_id}/manuals/upload",
        headers=auth_headers,
        files={"file": ("scanned.pdf", b"%PDF-1.4 fake content", "application/pdf")},
    ).json()

    status_response = client.get(
        f"/api/v1/manuals/{upload['id']}/ingestion-status", headers=auth_headers
    )
    assert status_response.json()["ingestion_status"] == "failed"


def test_upload_rejects_oversized_or_wrong_type(client, auth_headers, appliance_id):
    response = client.post(
        f"/api/v1/appliances/{appliance_id}/manuals/upload",
        headers=auth_headers,
        files={"file": ("notes.txt", b"just some text", "text/plain")},
    )
    assert response.status_code == 415
