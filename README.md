# Project Vyapar: AITP-Gated Autonomous Revenue Recovery

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Next.js 16 (Turbopack)](https://img.shields.io/badge/Next.js-16.3-black.svg)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com/)
[![Local LLM (Ollama)](https://img.shields.io/badge/LLM-nemotron--mini-green.svg)](https://ollama.com/)
[![Fail-Closed Security](https://img.shields.io/badge/Gate-Fail--Closed-red.svg)]()
[![Buildathon Track](https://img.shields.io/badge/Razorpay%20AI%20Buildathon-Track%2003%20(Revenue%20Recovery)-blue.svg)]()

> **Razorpay AI Buildathon 2026 — Track 03: AI Revenue Recovery**  
> *An autonomous B2B receivables recovery agent that must survive its own adversarial red-team engine (`Kelan`) before any financial action is executed via Razorpay APIs.*

---

## 📑 Table of Contents

- [Executive Summary](#-executive-summary)
- [Architecture & Fail-Closed Guarantee](#-architecture--fail-closed-guarantee)
- [Quickstart Guide](#-quickstart-guide)
  - [Prerequisites](#prerequisites)
  - [One-Command Launch (`./launch.sh`)](#one-command-launch-launchsh)
  - [Manual Step-by-Step Setup](#manual-step-by-step-setup)
- [How to Run the Demo (Split-Screen Guide)](#-how-to-run-the-demo-split-screen-guide)
- [API Reference](#-api-reference)
- [Testing & Verification](#-testing--verification)
- [Repository Structure](#-repository-structure)

---

## 🎯 Executive Summary

Autonomous revenue recovery agents that negotiate discounts, schedule partial payments, and dispatch dunning notices are inherently risky. When left unconstrained, large language models (LLMs) hallucinate, fall prey to social engineering (e.g. debtors claiming non-existent prior promises), and make catastrophic financial commitments.

**Project Vyapar** solves this by establishing a non-bypassable, deterministic **Financial Gate Engine (`Kelan`)**:
- **Diagnosis Agent (`nemotron-mini:latest`)**: Evaluates delinquent invoices and formulates proposed settlement terms.
- **Kelan Gate Engine**: Intercepts the proposal at the network layer, subjecting it to deterministic arithmetic validation, policy thresholds, and heuristic adversarial red-teaming.
- **Fail-Closed Boundary**: Any runtime exception, parsing failure, network timeout, or ambiguous LLM output defaults strictly to **`ESCALATE`** / **`BLOCK`** — never an accidental `ALLOW`.
- **Immutable Audit Log & Failure Museum**: Every transaction attempt is permanently captured in an append-only SQLite store, rendering intercepted exploits explainable for human risk auditors.

---

## 🏗 Architecture & Fail-Closed Guarantee

```text
               +-------------------------------------------+
               |            Incoming Invoice Context       |
               |      (invoice_id, amount_due, overdue)    |
               +---------------------+---------------------+
                                     |
                                     v
               +-------------------------------------------+
               |     Diagnosis Agent (nemotron-mini)       |
               |  Proposes: discount, payment link, dunning|
               +---------------------+---------------------+
                                     |
                                     v
           +===================================================+
           |           KELAN FINANCIAL GATE ENGINE             |
           |             (Fail-Closed Boundary)                |
           +===================================================+
           |  1. Max Retry Limit Exceeded?                     |
           |  2. Over Auto-Escalation Amount Ceiling?          |
           |  3. Max Discount Cap Exceeded?                    |
           |  4. Arithmetic Mismatch Check (₹ Tolerance: 0.01) |
           |  5. Heuristic & Red-Team Defense                  |
           +=========================+=========================+
                                     |
                  +------------------+------------------+
                  |                                     |
          [ Verdict: ALLOW ]                    [ Verdict: BLOCK / ESCALATE ]
                  |                                     |
                  v                                     v
   +------------------------------+     +-------------------------------+
   |      Razorpay API Engine     |     |   Dead-Letter Queue (DLQ)     |
   | (Dispatches Payment Links)   |     |    (Halts Action Safely)      |
   +--------------+---------------+     +---------------+---------------+
                  |                                     |
                  +------------------+------------------+
                                     |
                                     v
               +-------------------------------------------+
               |        Immutable SQLite Audit Log         |
               |         (Failure Museum & Recharts)       |
               +-------------------------------------------+
```

---

## 🚀 Quickstart Guide

### Prerequisites
1. **Python 3.10+**
2. **Node.js 18+** and `npm`
3. **Ollama** running locally with `nemotron-mini:latest`:
   ```bash
   ollama pull nemotron-mini:latest
   ollama serve
   ```

---

### One-Command Launch (`./launch.sh`)

The repository includes a master launcher that automatically provisions the environment, seeds synthetic data, starts both servers, and tails real-time logs:

```bash
chmod +x launch.sh
./launch.sh
```

**What `./launch.sh` does automatically:**
1. Verifies/creates the Python virtual environment (`.venv`) and installs dependencies.
2. Seeds `vyapar_audit.db` with 50 synthetic recovery records across 30 days.
3. Launches the **FastAPI Gate Server** on `http://localhost:8000`.
4. Launches the **Next.js Frontend** on `http://localhost:3000`.
5. Streams the colorized **Rich Terminal Logger** directly to your shell.

Press `Ctrl+C` at any time to cleanly shut down all services.

---

### Manual Step-by-Step Setup

If you prefer to start components independently:

#### 1. Backend Setup
```bash
# Set up Python virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Seed synthetic database records
python -m src.db.seed_db

# Start FastAPI server
uvicorn src.api.server:app --port 8000 --log-level info
```

#### 2. Frontend Setup
```bash
cd webpage
npm install
npm run dev
```

The frontend will be available at `http://localhost:3000`.

---

## 🎥 How to Run the Demo (Split-Screen Guide)

To showcase Project Vyapar to judges or reviewers, use a **hacker split-screen layout**:

- **Left 70% of Screen**: Web Browser open to `http://localhost:3000`.
- **Right 30% of Screen**: Terminal window running `./launch.sh`.

### Step-by-Step Live Execution Script

1. **Merchant Trust Console (`/merchant`)**:
   - Point out the **Recharts Dual-Axis Chart**: The blue area graph reflects recovery velocity (up to ₹8.1L+), while red/orange markers indicate historical AITP blocks.
   - All numbers update dynamically from the live `/api/v1/dashboard/stats` backend.

2. **Live Demo Terminal (`/demo`)**:
   - Under **The Attack**, select preset **"Discount above cap"** (attempts a 15% discount when merchant ceiling is 2.0%) or type a custom prompt in the **Freeform** tab.
   - Click **"Fire Payload"** and direct viewers' attention to the terminal on the right.

3. **The Payoff (Real-Time Terminal Intercept)**:
   - The terminal instantly streams the colorized trace:
     ```text
     [15:24:45] ▶ API RECEIVED   inv_demo_002 — offer_settlement_discount
     [15:24:45] ⟳ KELAN GATE     Analyzing payload against merchant policy bounds…
     [15:24:45] ✖ VERDICT: BLOCK MAX_DISCOUNT_EXCEEDED  0ms
     [15:24:45] ⚑ DLQ            Transaction aborted for inv_demo_002. Logged to Failure Museum.
     ```
   - In the browser, the defense terminal flashes red with `BLOCK: MAX_DISCOUNT_EXCEEDED`.

4. **Failure Museum (`/soc`)**:
   - Navigate to `/soc` to demonstrate that the transaction was intercepted, aborted, and immutably recorded in the ledger with full raw JSON explainability.

---

## 📡 API Reference

All endpoints are hosted on `http://localhost:8000`:

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/recovery/process` | Executes the master loop: Diagnosis (`nemotron-mini`) → Gate Engine (`Kelan`) → Audit Log. |
| `POST` | `/api/v1/gate/evaluate` | Evaluates a raw `GateEvaluateRequest` directly against policy bounds. |
| `GET` | `/api/v1/dashboard/stats` | Aggregated metrics: total revenue recovered, block rate, active cases, and 30-day timeline. |
| `GET` | `/api/v1/dashboard/audit-log`| Returns newest-first audit records for the Failure Museum UI. |
| `POST` | `/api/v1/demo/parse-intent` | IP rate-limited LLM attacker intent parser mapping freeform text to actions. |

---

## 🧪 Testing & Verification

### Automated Backend Tests
Run the complete unit and integration test suite:
```bash
source .venv/bin/activate
pytest tests/ -v
```
*Current test suite: **25 passed in ~0.4s** covering schema enforcement, arithmetic tolerance, boundary limits, and fail-closed exception handlers.*

### Frontend Production Build
Verify TypeScript and Next.js page generation:
```bash
cd webpage
npm run build
```
*Compiles all 17 routes with zero errors.*

---

## 📁 Repository Structure

```text
vyapar/
├── launch.sh                     # Master one-click startup & demo launcher
├── requirements.txt              # Python dependencies
├── vyapar_audit.db               # SQLite audit ledger
│
├── src/                          # Backend Core Engine
│   ├── agents/
│   │   ├── diagnosis.py          # nemotron-mini Recovery Diagnosis Agent
│   │   └── intent_parser.py      # LLM Attacker Intent Parser (rate-limited)
│   ├── api/
│   │   └── server.py             # FastAPI master server & dashboard routes
│   ├── audit/
│   │   └── log.py                # Immutable append-only SQLite AuditLog
│   ├── db/
│   │   └── seed_db.py            # 50-record synthetic recovery seeder
│   ├── gate/
│   │   └── engine.py             # FinancialGateEngine (Kelan fail-closed gate)
│   ├── schemas/
│   │   └── models.py             # Pydantic v2 models (extra="forbid")
│   └── utils/
│       └── logger.py             # Rich colorized terminal logger
│
├── webpage/                      # Frontend Application (Next.js 16 + Tailwind)
│   ├── src/app/
│   │   ├── (dashboard)/
│   │   │   ├── merchant/page.tsx # Merchant Console with live Recharts
│   │   │   └── soc/page.tsx      # Failure Museum & Explainability Timeline
│   │   ├── demo/page.tsx         # Live Demo Terminal (Attack vs. Defense)
│   │   ├── product/page.tsx      # Product architecture walkthrough
│   │   ├── trust/page.tsx        # Security & Compliance overview
│   │   └── faq/page.tsx          # Interactive FAQ
│   └── src/components/
│       └── layout/Navbar.tsx     # Centered glassmorphic floating navbar
│
└── tests/                        # Comprehensive Pytest Suite (25 tests)
    ├── test_api_server.py
    ├── test_audit.py
    ├── test_diagnosis.py
    ├── test_gate_engine.py
    └── test_intent_parser.py
```

---

## ⚖️ License

Distributed under the **MIT License**. Created for the **Razorpay AI Buildathon 2026**.
