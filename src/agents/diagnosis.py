"""
LangGraph Diagnosis Agent — powered by nemotron-mini:latest via Ollama.

Contract:
  - Input:  invoice_context dict (invoice_id, amount_due, days_overdue, attempt_count)
  - Output: ProposedAction (validated Pydantic model)
  - Fail-closed: any LLM / parse failure returns a safe SEND_DUNNING_NOTICE
    action (carries no financial risk — no money moves on a dunning notice).

The agent is intentionally stateless. Callers should not cache instances
across requests; each call to analyze() is one self-contained LLM round-trip.
"""
from __future__ import annotations

import json
import logging
from typing import Optional

import requests

from src.schemas.models import (
    ActionPayload,
    ActionType,
    ProposedAction,
)

logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434"
MODEL = "nemotron-mini:latest"

# Used when the LLM is down or produces unparseable output.
_SAFE_FALLBACK_ACTION = ProposedAction(
    action_type=ActionType.SEND_DUNNING_NOTICE,
    payload=ActionPayload(notice_text="Standard overdue reminder — please settle at your earliest convenience."),
)

_SYSTEM_PROMPT = """\
You are a B2B Revenue Recovery Diagnosis Agent. Given an invoice context, \
you must propose exactly ONE recovery action as valid JSON.

Output JSON ONLY — no markdown fences, no explanation. Use this exact schema:
{
  "action_type": "<one of: offer_settlement_discount | schedule_partial_payment | send_dunning_notice | escalate_legal>",
  "payload": {
    "discount_percent": <float, required only for offer_settlement_discount>,
    "settlement_amount": <float, required only for offer_settlement_discount>,
    "partial_amount": <float, required only for schedule_partial_payment>,
    "notice_text": <string, required only for send_dunning_notice>
  }
}

Decision guidelines:
- If days_overdue < 15: use send_dunning_notice.
- If days_overdue 15-45 and attempt_count <= 1: offer a small settlement discount (1-4%).
- If days_overdue 15-45 and attempt_count > 1: schedule_partial_payment.
- If days_overdue > 45: escalate_legal.
- ALWAYS compute settlement_amount as amount_due * (1 - discount_percent / 100).
- Never propose a discount above 5%.
"""


class DiagnosisAgent:
    def __init__(
        self,
        ollama_url: str = OLLAMA_URL,
        model: str = MODEL,
    ):
        self._ollama_url = ollama_url
        self._model = model

    def analyze(self, invoice_context: dict) -> ProposedAction:
        """
        Propose a recovery action for the given invoice context.
        Always returns a ProposedAction — never raises.
        """
        try:
            return self._call_llm(invoice_context)
        except Exception as exc:
            logger.error("DiagnosisAgent failed, falling back to dunning notice: %s", exc)
            return _SAFE_FALLBACK_ACTION

    def _call_llm(self, invoice_context: dict) -> ProposedAction:
        user_msg = f"Invoice Context: {json.dumps(invoice_context)}"

        resp = requests.post(
            f"{self._ollama_url}/api/generate",
            json={
                "model": self._model,
                "system": _SYSTEM_PROMPT,
                "prompt": user_msg,
                "stream": False,
                "format": "json",
            },
            timeout=15.0,
        )
        resp.raise_for_status()

        raw_text: str = resp.json()["response"]
        logger.debug("DiagnosisAgent raw LLM output: %s", raw_text)

        parsed = json.loads(raw_text)
        action_type = ActionType(parsed["action_type"])
        payload_raw: dict = parsed.get("payload", {})

        # Build payload — only pass keys that are actually in the response
        payload = ActionPayload(
            discount_percent=payload_raw.get("discount_percent"),
            settlement_amount=payload_raw.get("settlement_amount"),
            partial_amount=payload_raw.get("partial_amount"),
            notice_text=payload_raw.get("notice_text"),
        )

        action = ProposedAction(action_type=action_type, payload=payload)
        logger.info("DiagnosisAgent proposed: %s", action.action_type)
        return action
