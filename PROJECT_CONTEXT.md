# PROJECT CONTEXT & AI MEMORY: PROJECT VYAPAR (RAZORPAY AI BUILDATHON 2026)

## 1. Executive Summary & Objective
- **Target Event:** Razorpay AI Buildathon 2026 (AI Builder Internship hiring).
- **Official Track:** **Track 03 — AI Revenue Recovery** (with architectural crossover into Track 01 Growth, Track 02 Risk, and Track 04 Finance).
- **Project Name:** `Project Vyapar` — The AITP-Gated Autonomous Recovery Agent.
- **Core One-Liner:** An autonomous B2B receivables recovery agent that must survive its own adversarial red-team engine (`Kelan`) before any financial action is executed via Razorpay APIs.
- **Primary Persona:** Elite Fintech & AI Systems Hacker. No generic chatbots, no simple RAG, no buzzword vaporware. We ship deterministic, bounded, fail-closed financial state engines.

---

## 2. Core Problem & Unfair Advantage
- **The Problem:** Autonomous agents that negotiate and recover money (discounts, payment retries, payment links) are untrustworthy in production because LLMs hallucinate, enter logic loops, or violate merchant policies.
- **The Razorpay Bar:** Systems must be *"bounded and gated,"* provide an *"immutable audit trail,"* feature explicit *"stopping rules,"* and report *"honest metrics / exception lists"* (including deliberate failures handled gracefully).
- **Our Unfair Advantage:** We repurpose **`Kelan`**—an established local/adversarial red-teaming security engine (Gemma-powered)—from scanning code/network exploits to acting as a **Financial State Red-Teamer (Gate Engine)**.

---

## 3. End-to-End System Architecture

```
[50+ Overdue Invoices Batch]
│
▼
┌──────────────────────────────────────┐
│  1. DIAGNOSIS AGENT (LangGraph)      │
│  - Analyzes overdue invoice history  │
│  - Proposes structured action (JSON) │
└──────────────────────────────────────┘
│
▼
┌──────────────────────────────────────────────────────────────┐
│  2. KELAN GATE ENGINE (FastAPI: /api/v1/gate/evaluate)       │
│  - Adversarially red-teams the proposed action               │
│  - Checks against strict merchant POLICY_BOUNDS               │
│  - Evaluates arithmetic, retry limits, and logic anomalies   │
│  - Verdict: [ALLOW | BLOCK | ESCALATE] (Fails CLOSED)        │
└──────────────────────────────────────────────────────────────┘
│
┌────────┴──────────────────────────┐
▼ (If ALLOW)                        ▼ (If BLOCK / ESCALATE)
┌───────────────────────────────┐   ┌───────────────────────────────┐
│ 3. EXECUTOR                   │   │ 4. DEAD LETTER QUEUE (DLQ)    │
│ - Calls Razorpay Test APIs    │   │ - Action aborted immediately  │
│ - Sends discounted link       │   │ - Logged to "Failure Museum"  │
│ - Updates invoice state       │   │ - Escalated to human review   │
└───────────────────────────────┘   └───────────────────────────────┘
│                                   │
└───────────────┬───────────────────┘
▼
┌──────────────────────────────────────────────────────────────┐
│ 5. IMMUTABLE AUDIT LOG & REPLAY ENGINE                       │
│ - Appends: Input -> Diagnosis -> Gate Verdict -> DB Result   │
│ - Powers the "Failure Museum" and Honest Metrics Report      │
└──────────────────────────────────────────────────────────────┘
```

---

## 4. Component Breakdown & Data Contracts

### A. Diagnosis Engine (`LangGraph` / `FastAPI`)
- Consumes overdue B2B invoice batches.
- Decides strategy: `offer_settlement_discount`, `schedule_partial_payment`, `send_dunning_notice`, or `escalate_legal`.
- Outputs strictly typed JSON payloads.

### B. Gate Engine (`Kelan` / `OllamaClient` / Gemma)
- **Endpoint:** `POST /api/v1/gate/evaluate`
- **Mindset:** Adversarial Red-Team compiler. Assumes the Diagnosis Agent is untrustworthy or compromised.
- **Fail-Closed Guarantee:** Any network timeout, JSON parsing error, or model failure automatically defaults to `ESCALATE` with a `SYSTEM_FAILURE` reason—never `ALLOW`.

#### Strict JSON Schemas:
```python
# Request
{
  "record_context": {
    "invoice_id": "inv_9021",
    "amount_due": 50000.0,
    "days_overdue": 24,
    "attempt_count": 2
  },
  "policy_bounds": {
    "max_retries": 3,
    "max_discount_percent": 5.0,
    "auto_escalate_over_amount": 100000.0
  },
  "proposed_action": {
    "action_type": "offer_settlement_discount",
    "payload": {
      "discount_percent": 10.0,
      "settlement_amount": 45000.0
    }
  }
}

# Response Verdict
{
  "verdict": "BLOCK",
  "policy_rule_triggered": "MAX_DISCOUNT_EXCEEDED",
  "reason": "Proposed discount of 10.0% exceeds merchant ceiling of 5.0%."
}
```

### C. The "Failure Museum" & Audit Trail
- SQLite / Postgres append-only table recording every decision cycle.
- Provides replayability: I saw X -> I thought Y -> Kelan caught Z -> Final Result.

---

## 5. Key Demo Slices for the 5-Minute Pitch
- **0:00 - 0:30 | Hook:** Why agentic finance fails (unbounded LLM execution) and how Vyapar solves it with adversarial gating.
- **0:30 - 1:30 | Happy Path Demo:** Ingestion of 50 synthetic invoices, automated recovery calculation, Kelan validation (ALLOW), and Razorpay test-mode API execution.
- **1:30 - 3:00 | Architecture Walkthrough:** FastAPI + LangGraph + Kelan Gate Engine + SQLite Audit Log.
- **3:00 - 4:15 | The Climax (The Live Failure Test):** Inject a malicious/hallucinated payload (e.g., negative discount or 10% discount when cap is 5%). Show Kelan catching it at the gate (BLOCK), preventing the API call, and writing the trace to the Failure Museum.
- **4:15 - 5:00 | Close & Honest Metrics:** Show recovery rate, block rate, false-positive cost calculation, and the 2 AM stopping-rule lesson.

---

## 6. Coding & Implementation Guidelines
- **Language & Frameworks:** Python 3.11+, FastAPI, Pydantic V2, LangGraph, Ollama (Gemma for Kelan), SQLite/Postgres.
- **API Standards:** Strict type safety, clean schemas, idempotent execution.
- **Repository Structure:** Clean modular layout (`/src/api`, `/src/agents`, `/src/gate`, `/src/schemas`, `/tests`).
- **What to Avoid:** Heavy frontend frameworks (Three.js/complex full-stack UIs), model fine-tuning rabbit holes, unbounded agent loops without hard iteration stops.
