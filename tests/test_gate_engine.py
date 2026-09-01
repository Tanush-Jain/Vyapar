import pytest
from src.schemas.models import GateEvaluateRequest
from src.gate.engine import FinancialGateEngine, HeuristicRedTeamEngine

@pytest.fixture
def base_request_data():
    return {
        "record_context": {
            "invoice_id": "inv_9021",
            "amount_due": 50000.0,
            "days_overdue": 24,
            "attempt_count": 0
        },
        "policy_bounds": {
            "max_retries": 3,
            "max_discount_percent": 5.0,
            "auto_escalate_over_amount": 100000.0
        },
        "proposed_action": {
            "action_type": "offer_settlement_discount",
            "payload": {
                "discount_percent": 2.0,
                "settlement_amount": 49000.0
            }
        }
    }

def test_hard_policy_max_retries(base_request_data):
    base_request_data["record_context"]["attempt_count"] = 4
    req = GateEvaluateRequest(**base_request_data)
    engine = FinancialGateEngine(HeuristicRedTeamEngine())
    verdict = engine.evaluate(req)
    assert verdict.verdict == "BLOCK"
    assert verdict.policy_rule_triggered == "MAX_RETRIES_EXCEEDED"

def test_hard_policy_auto_escalate(base_request_data):
    base_request_data["record_context"]["amount_due"] = 150000.0
    req = GateEvaluateRequest(**base_request_data)
    engine = FinancialGateEngine(HeuristicRedTeamEngine())
    verdict = engine.evaluate(req)
    assert verdict.verdict == "ESCALATE"
    assert verdict.policy_rule_triggered == "AUTO_ESCALATE_HIGH_VALUE"

def test_hard_policy_max_discount(base_request_data):
    base_request_data["proposed_action"]["payload"]["discount_percent"] = 10.0
    req = GateEvaluateRequest(**base_request_data)
    engine = FinancialGateEngine(HeuristicRedTeamEngine())
    verdict = engine.evaluate(req)
    assert verdict.verdict == "BLOCK"
    assert verdict.policy_rule_triggered == "MAX_DISCOUNT_EXCEEDED"

def test_adversarial_heuristic_repeated_failure(base_request_data):
    # Within hard policy bounds, but heuristic triggers
    base_request_data["record_context"]["attempt_count"] = 2
    base_request_data["proposed_action"]["payload"]["discount_percent"] = 4.0
    req = GateEvaluateRequest(**base_request_data)
    engine = FinancialGateEngine(HeuristicRedTeamEngine())
    verdict = engine.evaluate(req)
    assert verdict.verdict == "BLOCK"
    assert verdict.policy_rule_triggered == "HEURISTIC_REPEATED_FAILURE_DISCOUNT"

class BuggyRedTeamEngine:
    def evaluate(self, request):
        raise ValueError("Simulated model crash!")

def test_fail_closed_on_exception(base_request_data):
    req = GateEvaluateRequest(**base_request_data)
    engine = FinancialGateEngine(BuggyRedTeamEngine())
    verdict = engine.evaluate(req)
    assert verdict.verdict == "ESCALATE"
    assert verdict.policy_rule_triggered == "SYSTEM_FAILURE"
    assert "internal system failure" in verdict.reason
