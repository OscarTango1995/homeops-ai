from app.ai.agents.research_agent import ResearchFindings
from app.ai.agents.synthesis_agent import DiagnosisResult
from app.ai.agents.triage_agent import TriageResult


def _triage(needs_research: bool) -> TriageResult:
    return TriageResult(
        urgency="low",
        issue_category="test issue",
        needs_research=needs_research,
        reasoning="test reasoning",
    )


def _diagnosis() -> DiagnosisResult:
    return DiagnosisResult(
        likely_causes=["Cause A"],
        recommended_next_steps=["Step A"],
        urgency="low",
        summary="Test summary.",
    )


def test_diagnose_skips_research_when_not_needed(
    client, auth_headers, appliance_id, monkeypatch
):
    monkeypatch.setattr(
        "app.ai.agents.diagnosis_graph.run_triage", lambda ctx, symptom: _triage(False)
    )
    research_calls = []
    monkeypatch.setattr(
        "app.ai.agents.diagnosis_graph.run_research",
        lambda *a, **k: research_calls.append(1) or ResearchFindings(evidence=[], sources=[]),
    )
    monkeypatch.setattr(
        "app.ai.agents.diagnosis_graph.run_synthesis", lambda *a, **k: _diagnosis()
    )

    response = client.post(
        f"/api/v1/appliances/{appliance_id}/diagnose",
        headers=auth_headers,
        json={"symptom_description": "It makes a weird noise sometimes."},
    )
    assert response.status_code == 200
    assert response.json()["summary"] == "Test summary."
    assert research_calls == []  # research node must not have run


def test_diagnose_runs_research_when_needed(client, auth_headers, appliance_id, monkeypatch):
    monkeypatch.setattr(
        "app.ai.agents.diagnosis_graph.run_triage", lambda ctx, symptom: _triage(True)
    )
    research_calls = []

    def _fake_research(*a, **k):
        research_calls.append(1)
        return ResearchFindings(evidence=["some evidence"], sources=["manual"])

    monkeypatch.setattr("app.ai.agents.diagnosis_graph.run_research", _fake_research)
    monkeypatch.setattr(
        "app.ai.agents.diagnosis_graph.run_synthesis", lambda *a, **k: _diagnosis()
    )

    response = client.post(
        f"/api/v1/appliances/{appliance_id}/diagnose",
        headers=auth_headers,
        json={"symptom_description": "It makes a weird noise sometimes."},
    )
    assert response.status_code == 200
    assert research_calls == [1]  # research node must have run exactly once


def test_diagnose_404_for_unowned_appliance(client, auth_headers, monkeypatch):
    monkeypatch.setattr(
        "app.ai.agents.diagnosis_graph.run_triage", lambda ctx, symptom: _triage(False)
    )
    fake_id = "00000000-0000-0000-0000-000000000000"
    response = client.post(
        f"/api/v1/appliances/{fake_id}/diagnose",
        headers=auth_headers,
        json={"symptom_description": "It makes a weird noise sometimes."},
    )
    assert response.status_code == 404


def test_diagnose_rejects_too_short_symptom(client, auth_headers, appliance_id):
    response = client.post(
        f"/api/v1/appliances/{appliance_id}/diagnose",
        headers=auth_headers,
        json={"symptom_description": "hi"},
    )
    assert response.status_code == 422
