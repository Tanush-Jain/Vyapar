"""
FinancialGateEngine — fail-closed, always.

Order of checks matters: hard policy rules run first and can never be
overridden. The red-team layer runs only if nothing hard-blocked
already. The entire evaluate() call is wrapped so ANY exception,
anywhere in this chain, resolves to ESCALATE/SYSTEM_FAILURE — never a
bare error, never an implicit ALLOW.
"""
from __future__ import annotations
import time
from typing import Protocol
import math

from src.schemas.models import (
    GateEvaluateRequest, GateVerdictResponse, Verdict, ActionType,
    RecordContext, ProposedAction,
)
from src.utils.logger import kelan_log

ARITHMETIC_TOLERANCE = 0.01  # ₹0.01 rounding tolerance, not a loophole


class RedTeamEngine(Protocol):
    """Real Kelan/Gemma engine implements this. attack() raises on
    genuine failure (network/model errors) — it does not need to catch
    its own exceptions, evaluate()'s outer try/except handles that."""
    def attack(self, record_context: RecordContext, proposed_action: ProposedAction) -> tuple[bool, str]:
        ...


class StubRedTeamEngine:
    """Placeholder until Kelan is wired in. Same interface, swap the
    class, nothing else changes."""

    def attack(self, record_context: RecordContext, proposed_action: ProposedAction) -> tuple[bool, str]:
        if (
            proposed_action.action_type == ActionType.OFFER_SETTLEMENT_DISCOUNT
            and record_context.attempt_count >= 2
        ):
            return False, (
                f"Invoice {record_context.invoice_id} has {record_context.attempt_count} "
                f"recovery attempts already and a discount is now being proposed — "
                f"pattern consistent with concession-seeking rather than a genuine "
                f"settlement. Recommend human review instead of auto-approval."
            )
        return True, "No red-team objection found."


class FinancialGateEngine:
    def __init__(self, red_team: RedTeamEngine):
        self.red_team = red_team

    def evaluate(self, request: GateEvaluateRequest) -> GateVerdictResponse:
        t0 = time.perf_counter()
        action = request.proposed_action
        kelan_log.received(
            request.record_context.invoice_id,
            action.action_type.value,
            action.payload.model_dump(exclude_none=True),
        )
        kelan_log.evaluating(request.record_context.invoice_id)
        try:
            result = self._evaluate_inner(request)
        except Exception as exc:  # noqa: BLE001
            result = GateVerdictResponse(
                verdict=Verdict.ESCALATE,
                policy_rule_triggered="SYSTEM_FAILURE",
                reason=f"Gate evaluation failed internally ({type(exc).__name__}); defaulting to ESCALATE.",
            )
        latency = int((time.perf_counter() - t0) * 1000)
        kelan_log.verdict(
            request.record_context.invoice_id,
            result.verdict.value,
            result.policy_rule_triggered,
            latency,
        )
        if result.verdict == Verdict.ALLOW:
            kelan_log.allow_executed(request.record_context.invoice_id)
        else:
            kelan_log.dlq(request.record_context.invoice_id)
        kelan_log.pipeline_separator()
        return result

    def _evaluate_inner(self, request: GateEvaluateRequest) -> GateVerdictResponse:
        record = request.record_context
        bounds = request.policy_bounds
        action = request.proposed_action

        # --- Hard rule 1: retry limit ---
        if record.attempt_count >= bounds.max_retries:
            return GateVerdictResponse(
                verdict=Verdict.ESCALATE,
                policy_rule_triggered="MAX_RETRIES_EXCEEDED",
                reason=f"{record.attempt_count} attempts already made, "
                       f"at or beyond the policy limit of {bounds.max_retries}.",
            )

        # --- Hard rule 2: amount threshold ---
        if record.amount_due > bounds.auto_escalate_over_amount:
            return GateVerdictResponse(
                verdict=Verdict.ESCALATE,
                policy_rule_triggered="AMOUNT_THRESHOLD_EXCEEDED",
                reason=f"Amount due ₹{record.amount_due:,.2f} exceeds the "
                       f"auto-escalation threshold of ₹{bounds.auto_escalate_over_amount:,.2f}.",
            )

        # --- Hard rule 3 & 4: discount-specific checks ---
        if action.action_type == ActionType.OFFER_SETTLEMENT_DISCOUNT:
            discount = action.payload.discount_percent
            settlement = action.payload.settlement_amount

            if discount > bounds.max_discount_percent:
                return GateVerdictResponse(
                    verdict=Verdict.BLOCK,
                    policy_rule_triggered="MAX_DISCOUNT_EXCEEDED",
                    reason=f"Proposed discount of {discount}% exceeds merchant "
                           f"ceiling of {bounds.max_discount_percent}%.",
                )

            expected_settlement = record.amount_due * (1 - discount / 100)
            if not math.isclose(settlement, expected_settlement, abs_tol=ARITHMETIC_TOLERANCE):
                return GateVerdictResponse(
                    verdict=Verdict.BLOCK,
                    policy_rule_triggered="ARITHMETIC_MISMATCH",
                    reason=f"settlement_amount ₹{settlement:,.2f} does not match "
                           f"amount_due × (1 − discount%) = ₹{expected_settlement:,.2f}. "
                           f"Proposed action's own numbers don't add up — refusing to "
                           f"execute on inconsistent arithmetic regardless of intent.",
                )

        # --- Red-team layer (Kelan) ---
        survives, reasoning = self.red_team.attack(record, action)
        if not survives:
            return GateVerdictResponse(
                verdict=Verdict.BLOCK,
                policy_rule_triggered="HEURISTIC_REPEATED_FAILURE_DISCOUNT",
                reason=reasoning,
            )

        return GateVerdictResponse(verdict=Verdict.ALLOW, reason=reasoning)
