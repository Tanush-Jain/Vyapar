import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient
from src.api.server import app
from src.schemas.models import Verdict

client = TestClient(app)

VALID_PAYLOAD = {
    "record_context": {
        "invoice_id": "inv_9021", "amount_due": 50000.0,
        "days_overdue": 24, "attempt_count": 0,
    },
    "policy_bounds": {
        "max_retries": 3, "max_discount_percent": 5.0,
        "auto_escalate_over_amount": 100000.0,
    },
    "proposed_action": {
        "action_type": "send_dunning_notice",
        "payload": {},
    },
}


def test_valid_request_returns_200_with_verdict():
    resp = client.post("/api/v1/gate/evaluate", json=VALID_PAYLOAD)
    assert resp.status_code == 200
    assert resp.json()["verdict"] in ("ALLOW", "BLOCK", "ESCALATE")


def test_malformed_input_returns_422_not_a_silent_allow():
    bad_payload = {**VALID_PAYLOAD}
    bad_payload["record_context"] = {**VALID_PAYLOAD["record_context"], "amount_due": -500.0}
    resp = client.post("/api/v1/gate/evaluate", json=bad_payload)
    assert resp.status_code == 422


def test_extraneous_field_rejected_at_http_layer():
    bad_payload = {**VALID_PAYLOAD, "sneaky_extra_field": True}
    resp = client.post("/api/v1/gate/evaluate", json=bad_payload)
    assert resp.status_code == 422


def test_deep_runtime_exception_still_yields_escalate_json(monkeypatch):
    """The actual Task 3 acceptance test: force an exception inside the
    engine after request validation has already succeeded, and prove
    the HTTP response is still a valid 200 + ESCALATE — never a bare
    500 or an unhandled traceback."""
    import src.api.server as server_module

    def exploding_evaluate(self, request):
        raise RuntimeError("simulated deep runtime failure")

    monkeypatch.setattr(
        server_module.FinancialGateEngine, "evaluate", exploding_evaluate
    )

    resp = client.post("/api/v1/gate/evaluate", json=VALID_PAYLOAD)
    assert resp.status_code == 200
    body = resp.json()
    assert body["verdict"] == Verdict.ESCALATE.value
    assert body["policy_rule_triggered"] == "SYSTEM_FAILURE"
