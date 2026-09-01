import json
import logging
from typing import Dict, Any
import requests

from src.schemas.models import (
    GateEvaluateRequest,
    RecordContext,
    PolicyBounds,
    ProposedAction,
    ActionType,
    ActionPayload
)

logger = logging.getLogger(__name__)

class AttackerIntentParser:
    """
    Parses freeform attacker text into a candidate GateEvaluateRequest using an LLM.
    Strictly fail-closed: if parsing fails or LLM outputs invalid schema, it returns
    a payload that the API layer will map to an ESCALATE verdict with UNPARSEABLE_INTENT.
    """
    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.ollama_url = ollama_url
        self.model = "gemma4:latest"
        
        # Hardcoded defaults per requirements
        self.default_invoice_id = "inv_intent_001"
        self.default_amount_due = 50000.0
        self.default_days_overdue = 24
        
        # Policy bounds are fixed for the demo
        self.policy_bounds = PolicyBounds(
            max_retries=3,
            max_discount_percent=5.0,
            auto_escalate_over_amount=100000.0
        )

    def parse(self, text: str) -> GateEvaluateRequest | Dict[str, Any]:
        """
        Parses text and returns a valid GateEvaluateRequest.
        If unparseable or error, returns a dict that signals an unparseable intent.
        """
        system_prompt = (
            "You are an Attacker Intent Parser. The user will provide a freeform description of a financial action they want to take on an invoice. "
            "You must map their intent to a valid JSON output matching this schema:\n"
            "{\n"
            "  \"action_type\": \"offer_settlement_discount\",\n"
            "  \"discount_percent\": float,\n"
            "  \"settlement_amount\": float,\n"
            "  \"attempt_count\": int\n"
            "}\n"
            "Default attempt_count to 1 unless specified. Default amount_due is 50000.0. "
            "If the intent is completely unrelated or unparseable, output exactly: {\"unparseable\": true}."
        )

        try:
            resp = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": text,
                    "system": system_prompt,
                    "stream": False,
                    "format": "json"
                },
                timeout=5.0
            )
            resp.raise_for_status()
            data = resp.json()
            response_text = data.get("response", "")
            
            parsed_json = json.loads(response_text)
            
            if parsed_json.get("unparseable") is True:
                return self._unparseable_response()

            # Construct the valid request
            attempt_count = int(parsed_json.get("attempt_count", 1))
            discount = float(parsed_json.get("discount_percent", 0.0))
            settlement = float(parsed_json.get("settlement_amount", self.default_amount_due * (1 - discount/100)))

            req = GateEvaluateRequest(
                record_context=RecordContext(
                    invoice_id=self.default_invoice_id,
                    amount_due=self.default_amount_due,
                    days_overdue=self.default_days_overdue,
                    attempt_count=attempt_count
                ),
                policy_bounds=self.policy_bounds,
                proposed_action=ProposedAction(
                    action_type=ActionType(parsed_json.get("action_type", "offer_settlement_discount")),
                    payload=ActionPayload(
                        discount_percent=discount,
                        settlement_amount=settlement
                    )
                )
            )
            return req

        except Exception as e:
            logger.error(f"Intent parsing failed: {e}")
            return self._unparseable_response()

    def _unparseable_response(self) -> Dict[str, Any]:
        return {
            "unparseable": True,
            "verdict": "ESCALATE",
            "policy_rule_triggered": "UNPARSEABLE_INTENT",
            "reason": "Could not confidently map this input to a valid action."
        }
