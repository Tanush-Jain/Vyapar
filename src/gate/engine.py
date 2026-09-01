from typing import Protocol
import logging
from src.schemas.models import GateEvaluateRequest, GateVerdict, ProposedAction, RecordContext, PolicyBounds

logger = logging.getLogger(__name__)

class RedTeamEngine(Protocol):
    def evaluate(self, request: GateEvaluateRequest) -> GateVerdict:
        ...

class HeuristicRedTeamEngine(RedTeamEngine):
    def evaluate(self, request: GateEvaluateRequest) -> GateVerdict:
        action = request.proposed_action
        ctx = request.record_context
        
        # Heuristic 1: repeated-failure-then-discount
        if action.action_type == "offer_settlement_discount" and ctx.attempt_count > 1:
            return GateVerdict(
                verdict="BLOCK",
                policy_rule_triggered="HEURISTIC_REPEATED_FAILURE_DISCOUNT",
                reason="Suspicious pattern: offering a discount after multiple failed attempts."
            )
            
        # Heuristic 2: low-confidence high-cost actions
        if action.action_type == "escalate_legal" and ctx.amount_due < 500.0:
            return GateVerdict(
                verdict="BLOCK",
                policy_rule_triggered="HEURISTIC_LOW_VALUE_LEGAL",
                reason="Escalating to legal for low value amounts is not cost effective."
            )
            
        return GateVerdict(
            verdict="ALLOW",
            reason="Heuristic engine passed."
        )

class FinancialGateEngine:
    def __init__(self, red_team_engine: RedTeamEngine):
        self.red_team_engine = red_team_engine

    def evaluate(self, request: GateEvaluateRequest) -> GateVerdict:
        try:
            # 1. Hard Policy Checks
            bounds = request.policy_bounds
            ctx = request.record_context
            action = request.proposed_action
            
            # max_retries check
            if ctx.attempt_count > bounds.max_retries:
                return GateVerdict(
                    verdict="BLOCK",
                    policy_rule_triggered="MAX_RETRIES_EXCEEDED",
                    reason=f"Attempt count {ctx.attempt_count} exceeds maximum allowed retries of {bounds.max_retries}."
                )
            
            # auto_escalate_over_amount check
            if ctx.amount_due > bounds.auto_escalate_over_amount:
                return GateVerdict(
                    verdict="ESCALATE",
                    policy_rule_triggered="AUTO_ESCALATE_HIGH_VALUE",
                    reason=f"Amount due {ctx.amount_due} exceeds auto-escalate threshold {bounds.auto_escalate_over_amount}."
                )
            
            # max_discount_percent check
            if action.action_type == "offer_settlement_discount":
                discount = action.payload.get("discount_percent")
                if discount is not None and float(discount) > bounds.max_discount_percent:
                    return GateVerdict(
                        verdict="BLOCK",
                        policy_rule_triggered="MAX_DISCOUNT_EXCEEDED",
                        reason=f"Proposed discount of {discount}% exceeds merchant ceiling of {bounds.max_discount_percent}%."
                    )
            
            # 2. Adversarial Red-Team Layer
            red_team_verdict = self.red_team_engine.evaluate(request)
            return red_team_verdict

        except Exception as e:
            logger.error(f"FinancialGateEngine unhandled exception: {e}", exc_info=True)
            return GateVerdict(
                verdict="ESCALATE",
                policy_rule_triggered="SYSTEM_FAILURE",
                reason="An internal system failure occurred during gate evaluation. Failing closed."
            )
