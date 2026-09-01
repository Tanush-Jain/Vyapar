import pytest
from fastapi.testclient import TestClient
from src.api.server import app, gate_engine
from src.schemas.models import GateEvaluateRequest

client = TestClient(app)

@pytest.fixture
def base_request_payload():
    return {
        "record_context": {
            "invoice_id": "inv_9021",
            "amount_due": 50000.0,
            "days_overdue": 24,
            "attempt_count": 1
        },
        "policy_bounds": {
            "max_retries": 3,
            "max_discount_percent": 5.0,
            "auto_escalate_over_amount": 100000.0
        },
        "proposed_action": {
            "action_type": "offer_settlement_discount",
            "payload": {
                "discount_percent": 4.0,
                "settlement_amount": 48000.0
            }
        }
    }

def test_api_evaluate_happy_path(base_request_payload):
    response = client.post("/api/v1/gate/evaluate", json=base_request_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["verdict"] == "ALLOW"
    assert data["policy_rule_triggered"] is None

def test_api_evaluate_validation_error_422():
    payload = {
        "record_context": {"invoice_id": "inv_123"} # Missing fields
    }
    response = client.post("/api/v1/gate/evaluate", json=payload)
    assert response.status_code == 422 # Pydantic validation catches it

def test_api_evaluate_fail_closed_on_internal_500(base_request_payload, monkeypatch):
    # Simulate a deep exception in the gate engine evaluate call
    def mock_evaluate(request: GateEvaluateRequest):
        raise RuntimeError("Simulated DB or memory crash!")
        
    monkeypatch.setattr(gate_engine, "evaluate", mock_evaluate)
    
    response = client.post("/api/v1/gate/evaluate", json=base_request_payload)
    
    # Assert we don't get a 500 status code page, but a structured ESCALATE JSON response!
    assert response.status_code == 200
    data = response.json()
    assert data["verdict"] == "ESCALATE"
    assert data["policy_rule_triggered"] == "SYSTEM_FAILURE"
    assert "Failing closed." in data["reason"]
