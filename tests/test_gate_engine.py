import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from pydantic import ValidationError

from src.schemas.models import (
    RecordContext, PolicyBounds, ActionPayload, ProposedAction,
    GateEvaluateRequest, ActionType, Verdict,
)
from src.gate.engine import FinancialGateEngine, StubRedTeamEngine


# ---------- helpers ----------

def make_request(
    invoice_id="inv_9021", amount_due=50000.0, days_overdue=24, attempt_count=0,
    max_retries=3, max_discount_percent=5.0, auto_escalate_over_amount=100000.0,
    action_type=ActionType.SEND_DUNNING_NOTICE, discount_percent=None,
    settlement_amount=None, partial_amount=None,
) -> GateEvaluateRequest:
    return GateEvaluateRequest(
        record_context=RecordContext(
            invoice_id=invoice_id, amount_due=amount_due,
            days_overdue=days_overdue, attempt_count=attempt_count,
        ),
        policy_bounds=PolicyBounds(
            max_retries=max_retries, max_discount_percent=max_discount_percent,
            auto_escalate_over_amount=auto_escalate_over_amount,
        ),
        proposed_action=ProposedAction(
            action_type=action_type,
            payload=ActionPayload(
                discount_percent=discount_percent, settlement_amount=settlement_amount,
                partial_amount=partial_amount,
            ),
        ),
    )


def make_engine() -> FinancialGateEngine:
    return FinancialGateEngine(red_team=StubRedTeamEngine())


# ---------- Task 1: schema tests ----------

def test_schema_rejects_extraneous_fields():
    with pytest.raises(ValidationError):
        RecordContext(invoice_id="inv_1", amount_due=100.0, days_overdue=1,
                       attempt_count=0, extra_field="not allowed")


def test_schema_rejects_invalid_values():
    with pytest.raises(ValidationError):
        RecordContext(invoice_id="inv_1", amount_due=-100.0, days_overdue=1, attempt_count=0)
    with pytest.raises(ValidationError):
        PolicyBounds(max_retries=3, max_discount_percent=150.0, auto_escalate_over_amount=1000.0)


def test_schema_rejects_discount_action_missing_payload_fields():
    with pytest.raises(ValidationError):
        ProposedAction(action_type=ActionType.OFFER_SETTLEMENT_DISCOUNT, payload=ActionPayload())


# ---------- Task 2: hard policy checks (one test per rule) ----------

def test_max_retries_exceeded_escalates():
    engine = make_engine()
    req = make_request(attempt_count=5, max_retries=3, action_type=ActionType.SCHEDULE_PARTIAL_PAYMENT,
                        partial_amount=1000.0)
    decision = engine.evaluate(req)
    assert decision.verdict == Verdict.ESCALATE
    assert decision.policy_rule_triggered == "MAX_RETRIES_EXCEEDED"


def test_max_discount_exceeded_blocks():
    engine = make_engine()
    req = make_request(
        attempt_count=0, action_type=ActionType.OFFER_SETTLEMENT_DISCOUNT,
        discount_percent=10.0, settlement_amount=45000.0, amount_due=50000.0,
        max_discount_percent=5.0,
    )
    decision = engine.evaluate(req)
    assert decision.verdict == Verdict.BLOCK
    assert decision.policy_rule_triggered == "MAX_DISCOUNT_EXCEEDED"


def test_auto_escalate_over_amount_escalates():
    engine = make_engine()
    req = make_request(
        amount_due=250000.0, auto_escalate_over_amount=100000.0,
        action_type=ActionType.SEND_DUNNING_NOTICE,
    )
    decision = engine.evaluate(req)
    assert decision.verdict == Verdict.ESCALATE
    assert decision.policy_rule_triggered == "AMOUNT_THRESHOLD_EXCEEDED"


def test_arithmetic_mismatch_blocks():
    """settlement_amount must actually equal amount_due * (1 - discount/100).
    This is the 'evaluates arithmetic... and logic anomalies' requirement
    from PROJECT_CONTEXT.md — not covered by any other test."""
    engine = make_engine()
    req = make_request(
        attempt_count=0, action_type=ActionType.OFFER_SETTLEMENT_DISCOUNT,
        discount_percent=5.0, settlement_amount=10000.0,  # should be 47500.0
        amount_due=50000.0, max_discount_percent=5.0,
    )
    decision = engine.evaluate(req)
    assert decision.verdict == Verdict.BLOCK
    assert decision.policy_rule_triggered == "ARITHMETIC_MISMATCH"


# ---------- adversarial / red-team case ----------

def test_repeated_failure_discount_heuristic_blocks():
    """attempt_count=2 is within max_retries=3 — no hard rule catches this
    alone. The red-team layer must catch the pattern: discount offered
    right after repeated failures."""
    engine = make_engine()
    req = make_request(
        attempt_count=2, max_retries=3, action_type=ActionType.OFFER_SETTLEMENT_DISCOUNT,
        discount_percent=4.0, settlement_amount=48000.0, amount_due=50000.0,
        max_discount_percent=5.0,
    )
    decision = engine.evaluate(req)
    assert decision.verdict == Verdict.BLOCK
    assert decision.policy_rule_triggered == "HEURISTIC_REPEATED_FAILURE_DISCOUNT"


# ---------- fail-closed ----------

def test_fail_closed_on_exception():
    class ExplodingRedTeam:
        def attack(self, record_context, proposed_action):
            raise RuntimeError("simulated model/engine crash")

    engine = FinancialGateEngine(red_team=ExplodingRedTeam())
    req = make_request(action_type=ActionType.SEND_DUNNING_NOTICE)
    decision = engine.evaluate(req)
    assert decision.verdict == Verdict.ESCALATE
    assert decision.policy_rule_triggered == "SYSTEM_FAILURE"


# ---------- clean allow ----------

def test_clean_case_allows():
    engine = make_engine()
    req = make_request(
        attempt_count=0, action_type=ActionType.OFFER_SETTLEMENT_DISCOUNT,
        discount_percent=3.0, settlement_amount=48500.0, amount_due=50000.0,
        max_discount_percent=5.0,
    )
    decision = engine.evaluate(req)
    assert decision.verdict == Verdict.ALLOW
