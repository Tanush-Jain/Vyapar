"""
Schemas — field-for-field match to PROJECT_CONTEXT.md Section 4B.
extra="forbid" everywhere: a request with an unexpected field is
rejected outright, not silently ignored. That's a deliberate security
property for a financial gate, not just strictness for its own sake.
"""
from __future__ import annotations
from enum import Enum
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator


class ActionType(str, Enum):
    OFFER_SETTLEMENT_DISCOUNT = "offer_settlement_discount"
    SCHEDULE_PARTIAL_PAYMENT = "schedule_partial_payment"
    SEND_DUNNING_NOTICE = "send_dunning_notice"
    ESCALATE_LEGAL = "escalate_legal"


class Verdict(str, Enum):
    ALLOW = "ALLOW"
    BLOCK = "BLOCK"
    ESCALATE = "ESCALATE"


class RecordContext(BaseModel):
    model_config = ConfigDict(extra="forbid")

    invoice_id: str = Field(min_length=1)
    amount_due: float = Field(gt=0)
    days_overdue: int = Field(ge=0)
    attempt_count: int = Field(ge=0)


class PolicyBounds(BaseModel):
    model_config = ConfigDict(extra="forbid")

    max_retries: int = Field(ge=0)
    max_discount_percent: float = Field(ge=0, le=100)
    auto_escalate_over_amount: float = Field(gt=0)


class ActionPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    discount_percent: Optional[float] = Field(default=None, ge=0, le=100)
    settlement_amount: Optional[float] = Field(default=None, gt=0)
    partial_amount: Optional[float] = Field(default=None, gt=0)
    schedule_date: Optional[str] = None
    notice_text: Optional[str] = None


class ProposedAction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action_type: ActionType
    payload: ActionPayload

    @model_validator(mode="after")
    def _payload_matches_action(self) -> "ProposedAction":
        """A discount action without discount/settlement fields (or vice
        versa) is a malformed proposal — reject it at the schema layer
        before it ever reaches gate logic. Fail-closed starts at
        validation, not just inside the engine."""
        if self.action_type == ActionType.OFFER_SETTLEMENT_DISCOUNT:
            if self.payload.discount_percent is None or self.payload.settlement_amount is None:
                raise ValueError(
                    "offer_settlement_discount requires both discount_percent "
                    "and settlement_amount in payload"
                )
        if self.action_type == ActionType.SCHEDULE_PARTIAL_PAYMENT:
            if self.payload.partial_amount is None:
                raise ValueError("schedule_partial_payment requires partial_amount in payload")
        return self


class GateEvaluateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    record_context: RecordContext
    policy_bounds: PolicyBounds
    proposed_action: ProposedAction


class GateVerdictResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    verdict: Verdict
    policy_rule_triggered: Optional[str] = None
    reason: str
