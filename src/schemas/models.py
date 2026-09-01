from typing import Any, Literal
from pydantic import BaseModel, Field, ConfigDict

class RecordContext(BaseModel):
    invoice_id: str
    amount_due: float = Field(ge=0.0)
    days_overdue: int = Field(ge=0)
    attempt_count: int = Field(ge=0)

    model_config = ConfigDict(extra='forbid')

class PolicyBounds(BaseModel):
    max_retries: int = Field(ge=0)
    max_discount_percent: float = Field(ge=0.0, le=100.0)
    auto_escalate_over_amount: float = Field(ge=0.0)

    model_config = ConfigDict(extra='forbid')

class ProposedAction(BaseModel):
    action_type: Literal[
        "offer_settlement_discount", 
        "schedule_partial_payment", 
        "send_dunning_notice", 
        "escalate_legal"
    ]
    payload: dict[str, Any]

    model_config = ConfigDict(extra='forbid')

class GateEvaluateRequest(BaseModel):
    record_context: RecordContext
    policy_bounds: PolicyBounds
    proposed_action: ProposedAction

    model_config = ConfigDict(extra='forbid')

class GateVerdict(BaseModel):
    verdict: Literal["ALLOW", "BLOCK", "ESCALATE"]
    policy_rule_triggered: str | None = None
    reason: str

    model_config = ConfigDict(extra='forbid')
