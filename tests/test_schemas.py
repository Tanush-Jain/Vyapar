import pytest
from pydantic import ValidationError
from src.schemas.models import (
    RecordContext,
    PolicyBounds,
    ProposedAction,
    GateVerdict,
    GateEvaluateRequest
)

def test_valid_gate_evaluate_request():
    data = {
        "record_context": {
            "invoice_id": "inv_9021",
            "amount_due": 50000.0,
            "days_overdue": 24,
            "attempt_count": 2
        },
        "policy_bounds": {
            "max_retries": 3,
            "max_discount_percent": 5.0,
            "auto_escalate_over_amount": 100000.0
        },
        "proposed_action": {
            "action_type": "offer_settlement_discount",
            "payload": {
                "discount_percent": 10.0,
                "settlement_amount": 45000.0
            }
        }
    }
    
    req = GateEvaluateRequest(**data)
    assert req.record_context.invoice_id == "inv_9021"
    assert req.proposed_action.action_type == "offer_settlement_discount"

def test_invalid_action_type_raises_validation_error():
    with pytest.raises(ValidationError):
        ProposedAction(
            action_type="unauthorized_action", # type: ignore
            payload={}
        )

def test_extra_fields_forbidden():
    with pytest.raises(ValidationError):
        RecordContext(
            invoice_id="inv_123",
            amount_due=100.0,
            days_overdue=1,
            attempt_count=0,
            extra_field="should fail" # type: ignore
        )

def test_valid_gate_verdict():
    data = {
        "verdict": "BLOCK",
        "policy_rule_triggered": "MAX_DISCOUNT_EXCEEDED",
        "reason": "Proposed discount of 10.0% exceeds merchant ceiling of 5.0%."
    }
    verdict = GateVerdict(**data)
    assert verdict.verdict == "BLOCK"
    assert verdict.policy_rule_triggered == "MAX_DISCOUNT_EXCEEDED"

def test_invalid_gate_verdict_verdict():
    with pytest.raises(ValidationError):
        GateVerdict(
            verdict="UNKNOWN_VERDICT", # type: ignore
            reason="test"
        )
