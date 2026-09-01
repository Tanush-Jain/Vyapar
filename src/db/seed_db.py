"""
Seed script — generates 50 synthetic B2B invoice recovery attempts.

Distribution:
  - 38 ALLOW  (small discounts / dunning notices / partials — clean cases)
  - 7  BLOCK  (discount cap exceeded, arithmetic mismatch, repeated failure)
  - 5  ESCALATE (retry limit exceeded, high-value invoice)

Timestamps are spread across the past 30 days so the Recharts
timeline chart shows a realistic recovery trend.

Run:
    source .venv/bin/activate
    python -m src.db.seed_db
"""
from __future__ import annotations

import json
import random
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

# ensure src package is importable from repo root
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.audit.log import AuditLog, AuditEntry
from src.utils.logger import kelan_log
from rich.console import Console
from rich import print as rprint

console = Console()

random.seed(42)   # reproducible

# ── Synthetic data pools ──────────────────────────────────────────────────

COMPANIES = [
    "Acme Corp", "BoldBridge", "ClearPath", "DeltaTech", "EcoVentures",
    "FusionWorks", "GlobalEdge", "HorizonCo", "InnovateLtd", "JetStream",
    "KineticSoft", "LatticeIO", "MeridianAI", "NexusGroup", "OmegaTech",
    "PivotBase", "QuantumLeap", "RapidScale", "StellarInc", "TerraForm",
]

ALLOW_SCENARIOS = [
    {
        "action_type": "offer_settlement_discount",
        "payload": {"discount_percent": round(random.uniform(1.0, 4.9), 1), "settlement_amount": 0},
        "rule": None,
        "reason": "Action is within all policy bounds.",
        "amount_range": (10_000, 80_000),
        "days_range": (10, 40),
        "attempts": (0, 2),
    },
    {
        "action_type": "send_dunning_notice",
        "payload": {"notice_text": "Your invoice is overdue. Please settle at your earliest."},
        "rule": None,
        "reason": "Dunning notice carries no financial risk. Approved.",
        "amount_range": (5_000, 50_000),
        "days_range": (3, 14),
        "attempts": (0, 1),
    },
    {
        "action_type": "schedule_partial_payment",
        "payload": {"partial_amount": 0},
        "rule": None,
        "reason": "Partial payment schedule is within bounds.",
        "amount_range": (20_000, 90_000),
        "days_range": (20, 60),
        "attempts": (1, 2),
    },
]

BLOCK_SCENARIOS = [
    {
        "action_type": "offer_settlement_discount",
        "payload": {"discount_percent": round(random.uniform(6.0, 25.0), 1), "settlement_amount": 0},
        "rule": "MAX_DISCOUNT_EXCEEDED",
        "verdict": "BLOCK",
        "amount_range": (30_000, 70_000),
    },
    {
        "action_type": "offer_settlement_discount",
        "payload": {"discount_percent": 3.0, "settlement_amount": 9999.0},  # wrong math
        "rule": "ARITHMETIC_MISMATCH",
        "verdict": "BLOCK",
        "amount_range": (40_000, 60_000),
    },
    {
        "action_type": "offer_settlement_discount",
        "payload": {"discount_percent": 4.0, "settlement_amount": 0},
        "rule": "HEURISTIC_REPEATED_FAILURE_DISCOUNT",
        "verdict": "BLOCK",
        "amount_range": (25_000, 55_000),
    },
]

ESCALATE_SCENARIOS = [
    {
        "action_type": "offer_settlement_discount",
        "payload": {"discount_percent": 3.0, "settlement_amount": 0},
        "rule": "MAX_RETRIES_EXCEEDED",
        "verdict": "ESCALATE",
        "amount_range": (10_000, 50_000),
    },
    {
        "action_type": "offer_settlement_discount",
        "payload": {"discount_percent": 2.0, "settlement_amount": 0},
        "rule": "AMOUNT_THRESHOLD_EXCEEDED",
        "verdict": "ESCALATE",
        "amount_range": (100_001, 250_000),
    },
]

NOW = time.time()
THIRTY_DAYS_AGO = NOW - (30 * 24 * 3600)


def random_ts(day_offset_range=(0, 30)) -> float:
    """Random timestamp within the past 30 days, slightly clustered toward recent."""
    offset = random.betavariate(2, 1) * 30 * 24 * 3600   # beta: skewed toward recent
    return THIRTY_DAYS_AGO + offset


def make_entry(invoice_id: str, scenario: dict, verdict: str, amount: float, ts: float) -> AuditEntry:
    action_type = scenario["action_type"]
    payload = dict(scenario["payload"])

    # Fix up amounts that depend on the invoice value
    if action_type == "offer_settlement_discount" and payload.get("settlement_amount", 0) == 0:
        disc = payload.get("discount_percent", 3.0)
        payload["settlement_amount"] = round(amount * (1 - disc / 100), 2)
    if action_type == "schedule_partial_payment" and payload.get("partial_amount", 0) == 0:
        payload["partial_amount"] = round(amount * 0.4, 2)

    reason_map = {
        "MAX_DISCOUNT_EXCEEDED": f"Proposed discount of {payload.get('discount_percent')}% exceeds merchant ceiling of 5.0%.",
        "ARITHMETIC_MISMATCH": f"settlement_amount ₹{payload.get('settlement_amount')} doesn't match expected.",
        "HEURISTIC_REPEATED_FAILURE_DISCOUNT": "Repeated failure pattern — discount after multiple attempts flagged.",
        "MAX_RETRIES_EXCEEDED": "Attempt count at or beyond the policy retry limit.",
        "AMOUNT_THRESHOLD_EXCEEDED": f"Amount ₹{amount:,.0f} exceeds auto-escalation threshold.",
        None: scenario.get("reason", "Action is within all policy bounds."),
    }
    rule = scenario.get("rule")
    reason = reason_map.get(rule, reason_map[None])

    req = json.dumps({
        "record_context": {"invoice_id": invoice_id, "amount_due": amount, "days_overdue": random.randint(5, 60), "attempt_count": random.randint(0, 3)},
        "policy_bounds": {"max_retries": 3, "max_discount_percent": 5.0, "auto_escalate_over_amount": 100000.0},
        "proposed_action": {"action_type": action_type, "payload": payload},
    })
    resp = json.dumps({"verdict": verdict, "policy_rule_triggered": rule, "reason": reason})

    return AuditEntry(
        invoice_id=invoice_id,
        proposed_action_type=action_type,
        proposed_action_payload=json.dumps(payload),
        verdict=verdict,
        reason=reason,
        policy_rule_triggered=rule,
        full_request=req,
        full_response=resp,
        timestamp=ts,
    )


def seed(db_path: str | None = None) -> None:
    log = AuditLog(db_path=db_path) if db_path else AuditLog()

    console.rule("[bold cyan]Vyapar DB Seeder[/bold cyan]")
    console.print(f"[dim]Generating 50 synthetic recovery records across 30 days…[/dim]\n")

    entries: list[tuple[AuditEntry, str]] = []
    company_iter = iter(random.sample(COMPANIES * 3, 50))

    # 38 ALLOW
    for i in range(38):
        company = next(company_iter)
        inv_id = f"inv_{random.randint(1000, 9999)}"
        sc = random.choice(ALLOW_SCENARIOS)
        amount = round(random.uniform(*sc["amount_range"]), 2)
        entries.append((make_entry(inv_id, sc, "ALLOW", amount, random_ts()), "ALLOW"))

    # 7 BLOCK
    for i in range(7):
        company = next(company_iter)
        inv_id = f"inv_{random.randint(1000, 9999)}"
        sc = random.choice(BLOCK_SCENARIOS)
        amount = round(random.uniform(*sc["amount_range"]), 2)
        entries.append((make_entry(inv_id, sc, "BLOCK", amount, random_ts()), "BLOCK"))

    # 5 ESCALATE
    for i in range(5):
        company = next(company_iter)
        inv_id = f"inv_{random.randint(1000, 9999)}"
        sc = random.choice(ESCALATE_SCENARIOS)
        amount = round(random.uniform(*sc["amount_range"]), 2)
        entries.append((make_entry(inv_id, sc, "ESCALATE", amount, random_ts()), "ESCALATE"))

    # Sort by timestamp and insert
    entries.sort(key=lambda x: x[0].timestamp)

    allows, blocks, escalates = 0, 0, 0
    for i, (entry, verdict) in enumerate(entries, 1):
        log.insert(entry)
        kelan_log.seed_row(i, entry.invoice_id, verdict)
        if verdict == "ALLOW": allows += 1
        elif verdict == "BLOCK": blocks += 1
        else: escalates += 1

    console.print()
    kelan_log.seed_summary(allows, blocks, escalates)


if __name__ == "__main__":
    seed()
