"""
FastAPI server — Vyapar Gate Engine + Full Recovery Pipeline.

Endpoints:
  POST /api/v1/gate/evaluate         — raw gate evaluation (existing)
  POST /api/v1/recovery/process      — full pipeline: Diagnosis → Gate → Audit
  GET  /api/v1/dashboard/audit-log   — Failure Museum data feed
  POST /api/v1/demo/parse-intent     — Attacker Intent Parser (rate-limited)
"""
import json
import time
import logging
from typing import Dict, Any, Optional

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.schemas.models import (
    GateEvaluateRequest,
    GateVerdictResponse,
    Verdict,
    PolicyBounds,
    RecordContext,
    ProposedAction,
    ActionType,
    ActionPayload,
)
from src.gate.engine import FinancialGateEngine, StubRedTeamEngine
from src.agents.diagnosis import DiagnosisAgent
from src.agents.intent_parser import AttackerIntentParser
from src.audit.log import AuditLog, AuditEntry

logger = logging.getLogger(__name__)

# ── App + CORS ──────────────────────────────────────────────────────────────

app = FastAPI(title="Vyapar Gate Engine", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Singletons ───────────────────────────────────────────────────────────────

_engine = FinancialGateEngine(red_team=StubRedTeamEngine())
_audit_log = AuditLog()            # uses default vyapar_audit.db
_intent_parser = AttackerIntentParser()
_diagnosis_agent = DiagnosisAgent()

# ── Default policy bounds for the demo pipeline ──────────────────────────────

DEFAULT_POLICY = PolicyBounds(
    max_retries=3,
    max_discount_percent=5.0,
    auto_escalate_over_amount=100_000.0,
)

# ── Rate limiting (intent parser endpoint only) ───────────────────────────────

_rate_limits: dict[str, list[float]] = {}


# ════════════════════════════════════════════════════════════════════════════
# 1. Existing: raw gate evaluation
# ════════════════════════════════════════════════════════════════════════════

@app.post("/api/v1/gate/evaluate", response_model=GateVerdictResponse)
def evaluate(request: GateEvaluateRequest) -> GateVerdictResponse:
    try:
        return _engine.evaluate(request)
    except Exception as exc:
        return GateVerdictResponse(
            verdict=Verdict.ESCALATE,
            policy_rule_triggered="SYSTEM_FAILURE",
            reason=f"Unhandled error at the API boundary ({type(exc).__name__}); defaulting to ESCALATE.",
        )


# ════════════════════════════════════════════════════════════════════════════
# 2. Full recovery pipeline
# ════════════════════════════════════════════════════════════════════════════

class ProcessRequest(BaseModel):
    invoice_context: dict          # invoice_id, amount_due, days_overdue, attempt_count
    policy_bounds: Optional[dict] = None   # overrides DEFAULT_POLICY if supplied


@app.post("/api/v1/recovery/process")
def process_recovery_action(req: ProcessRequest) -> Dict[str, Any]:
    """
    Runs the full Vyapar pipeline:
      1. Diagnosis Agent (nemotron-mini) → proposes an action
      2. Kelan Gate Engine              → evaluates the action
      3. Audit Log                      → records the full trace (immutable)
      4. Returns the structured result the UI needs

    Always returns a 200 with a structured body — never a raw 500.
    Errors at any layer default to ESCALATE (fail-closed).
    """
    try:
        # ── Step 1: Diagnosis ────────────────────────────────────────────────
        proposed_action: ProposedAction = _diagnosis_agent.analyze(req.invoice_context)

        # ── Step 2: Build GateEvaluateRequest ────────────────────────────────
        # Validate invoice_context fields — fall back to safe defaults if malformed
        ctx_raw = req.invoice_context
        try:
            record_context = RecordContext(
                invoice_id=str(ctx_raw.get("invoice_id", "unknown")),
                amount_due=float(ctx_raw.get("amount_due", 0.0)) or 1.0,  # gt=0
                days_overdue=int(ctx_raw.get("days_overdue", 0)),
                attempt_count=int(ctx_raw.get("attempt_count", 0)),
            )
        except Exception:
            record_context = RecordContext(
                invoice_id=str(ctx_raw.get("invoice_id", "unknown")),
                amount_due=1.0,
                days_overdue=0,
                attempt_count=0,
            )

        # Merge supplied policy bounds with defaults
        if req.policy_bounds:
            try:
                policy_bounds = PolicyBounds(**req.policy_bounds)
            except Exception:
                policy_bounds = DEFAULT_POLICY
        else:
            policy_bounds = DEFAULT_POLICY

        gate_request = GateEvaluateRequest(
            record_context=record_context,
            policy_bounds=policy_bounds,
            proposed_action=proposed_action,
        )

        # ── Step 3: Gate evaluation ──────────────────────────────────────────
        gate_verdict: GateVerdictResponse = _engine.evaluate(gate_request)

        # ── Step 4: Audit log (always, regardless of verdict) ────────────────
        audit_entry = AuditEntry(
            invoice_id=record_context.invoice_id,
            proposed_action_type=proposed_action.action_type.value,
            proposed_action_payload=json.dumps(proposed_action.payload.model_dump(exclude_none=True)),
            verdict=gate_verdict.verdict.value,
            reason=gate_verdict.reason,
            policy_rule_triggered=gate_verdict.policy_rule_triggered,
            full_request=gate_request.model_dump_json(),
            full_response=gate_verdict.model_dump_json(),
            timestamp=time.time(),
        )
        _audit_log.insert(audit_entry)

        # ── Step 5: Return structured result ─────────────────────────────────
        verdict_val = gate_verdict.verdict.value
        return {
            "status": "success" if verdict_val == "ALLOW" else "blocked",
            "verdict": verdict_val,
            "proposed_action": {
                "action_type": proposed_action.action_type.value,
                "payload": proposed_action.payload.model_dump(exclude_none=True),
            },
            "audit": {
                "invoice_id": audit_entry.invoice_id,
                "verdict": audit_entry.verdict,
                "reason": audit_entry.reason,
                "policy_rule_triggered": audit_entry.policy_rule_triggered,
                "timestamp": audit_entry.timestamp,
            },
        }

    except Exception as exc:
        logger.exception("Unhandled error in /recovery/process — escalating")
        return {
            "status": "blocked",
            "verdict": "ESCALATE",
            "proposed_action": None,
            "audit": {
                "invoice_id": req.invoice_context.get("invoice_id", "unknown"),
                "verdict": "ESCALATE",
                "reason": f"Pipeline error ({type(exc).__name__}) — fail-closed.",
                "policy_rule_triggered": "SYSTEM_FAILURE",
                "timestamp": time.time(),
            },
        }


# ════════════════════════════════════════════════════════════════════════════
# 3. Dashboard: audit log feed
# ════════════════════════════════════════════════════════════════════════════

@app.get("/api/v1/dashboard/audit-log")
def get_audit_log() -> list[dict]:
    """Returns all audit entries newest-first. The Failure Museum polls this."""
    return _audit_log.get_all()


@app.get("/api/v1/dashboard/stats")
def get_dashboard_stats() -> Dict[str, Any]:
    """
    Aggregated stats for the Merchant Trust Console.
    Returns totals + a day-by-day timeline for the Recharts AreaChart.
    """
    from datetime import datetime, timezone, timedelta
    import math

    rows = _audit_log.get_all()

    total = len(rows)
    blocks = sum(1 for r in rows if r["verdict"] == "BLOCK")
    escalates = sum(1 for r in rows if r["verdict"] == "ESCALATE")
    allows = total - blocks - escalates

    # Estimate recovered amount: ALLOW rows with offer_settlement_discount
    recovered = 0.0
    for r in rows:
        if r["verdict"] == "ALLOW" and r["proposed_action_type"] == "offer_settlement_discount":
            try:
                payload = json.loads(r["proposed_action_payload"])
                req = json.loads(r["full_request"])
                amount = req["record_context"]["amount_due"]
                disc = payload.get("discount_percent", 0)
                recovered += amount * (1 - disc / 100)
            except Exception:
                pass
        elif r["verdict"] == "ALLOW" and r["proposed_action_type"] == "schedule_partial_payment":
            try:
                payload = json.loads(r["proposed_action_payload"])
                recovered += payload.get("partial_amount", 0)
            except Exception:
                pass

    block_rate = round((blocks / total * 100) if total else 0, 1)

    # Build day-by-day timeline for the last 30 days
    now = time.time()
    thirty_ago = now - (30 * 24 * 3600)
    timeline_map: dict[str, dict] = {}

    for r in rows:
        ts = r["timestamp"]
        if ts < thirty_ago:
            continue
        day = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
        if day not in timeline_map:
            timeline_map[day] = {"date": day, "recovered": 0.0, "blocks": 0, "allows": 0}
        if r["verdict"] == "BLOCK":
            timeline_map[day]["blocks"] += 1
        elif r["verdict"] == "ALLOW":
            timeline_map[day]["allows"] += 1
            if r["proposed_action_type"] == "offer_settlement_discount":
                try:
                    req = json.loads(r["full_request"])
                    payload = json.loads(r["proposed_action_payload"])
                    amount = req["record_context"]["amount_due"]
                    disc = payload.get("discount_percent", 0)
                    timeline_map[day]["recovered"] += amount * (1 - disc / 100)
                except Exception:
                    pass

    timeline = sorted(timeline_map.values(), key=lambda x: x["date"])
    # Round recovered values
    for t in timeline:
        t["recovered"] = round(t["recovered"])

    return {
        "total_records": total,
        "allows": allows,
        "blocks": blocks,
        "escalates": escalates,
        "block_rate_percent": block_rate,
        "total_recovered": round(recovered),
        "active_cases": allows,
        "timeline": timeline,
    }


# ════════════════════════════════════════════════════════════════════════════
# 4. Demo: attacker intent parser (rate-limited)
# ════════════════════════════════════════════════════════════════════════════

class IntentParseRequest(BaseModel):
    text: str


@app.post("/api/v1/demo/parse-intent")
def parse_intent(request: Request, body: IntentParseRequest) -> Dict[str, Any]:
    ip = request.client.host if request.client else "unknown"
    now = time.time()

    if ip not in _rate_limits:
        _rate_limits[ip] = []
    _rate_limits[ip] = [ts for ts in _rate_limits[ip] if now - ts < 60]

    if len(_rate_limits[ip]) >= 5:
        raise HTTPException(status_code=429, detail="Rate limit exceeded. Please try again later.")

    _rate_limits[ip].append(now)

    parsed = _intent_parser.parse(body.text)
    if isinstance(parsed, dict):
        return parsed
    return parsed.model_dump()
