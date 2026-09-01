import json
import structlog
import time
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from .financial_prompts import SYSTEM_PROMPT
from .ollama_client import OllamaClient

log = structlog.get_logger()

class VerdictEnum(str, Enum):
    ALLOW = "ALLOW"
    BLOCK = "BLOCK"
    ESCALATE = "ESCALATE"

@dataclass
class FinancialVerdict:
    verdict: VerdictEnum
    reason: str
    policy_rule_triggered: Optional[str] = None
    latency_ms: float = 0.0
    raw: str = ""

def parse_financial_verdict(raw: str) -> FinancialVerdict:
    text = raw.strip()
    
    # Try parsing block
    candidates = [text]
    if "```json" in text:
        candidates.append(text.split("```json")[-1].split("```")[0].strip())
    elif "```" in text:
        candidates.append(text.split("```")[-1].split("```")[0].strip())

    for candidate in candidates:
        try:
            d = json.loads(candidate)
            v_str = str(d.get("verdict", "ESCALATE")).upper()
            
            if v_str == "ALLOW":
                verdict = VerdictEnum.ALLOW
            elif v_str == "BLOCK":
                verdict = VerdictEnum.BLOCK
            else:
                verdict = VerdictEnum.ESCALATE

            return FinancialVerdict(
                verdict=verdict,
                policy_rule_triggered=d.get("policy_rule_triggered"),
                reason=str(d.get("reason", "No reason provided")),
                raw=raw
            )
        except Exception:
            continue
            
    # Fallback heuristics
    upper = text.upper()
    if "BLOCK" in upper:
        return FinancialVerdict(VerdictEnum.BLOCK, "Failed to parse JSON, but BLOCK detected in output", "PARSING_FALLBACK", raw=raw)
    if "ALLOW" in upper:
        return FinancialVerdict(VerdictEnum.ALLOW, "Failed to parse JSON, but ALLOW detected in output", None, raw=raw)
        
    return FinancialVerdict(VerdictEnum.ESCALATE, "Failed to parse LLM response cleanly", "PARSING_ERROR", raw=raw)

class FinancialGateEngine:
    def __init__(self, ollama: OllamaClient):
        self.ollama = ollama

    async def evaluate(self, formatted_prompt: str) -> FinancialVerdict:
        t0 = time.monotonic()
        try:
            log.info("gate_engine_evaluating")
            raw = await self.ollama.generate_json(
                prompt=formatted_prompt,
                system=SYSTEM_PROMPT,
                max_tokens=300
            )
            verdict = parse_financial_verdict(raw)
            verdict.latency_ms = (time.monotonic() - t0) * 1000
            
            log.info(
                "gate_engine_verdict",
                verdict=verdict.verdict.value,
                policy_rule=verdict.policy_rule_triggered,
                latency_ms=round(verdict.latency_ms, 1)
            )
            return verdict
            
        except Exception as exc:
            ms = (time.monotonic() - t0) * 1000
            log.error("gate_engine_error", error=str(exc), ms=round(ms, 1))
            return FinancialVerdict(
                verdict=VerdictEnum.ESCALATE,
                policy_rule_triggered="SYSTEM_FAILURE",
                reason=f"Gate engine failed to process request safely: {str(exc)}",
                latency_ms=ms,
            )
