# Attacker Intent Parser — new component (backend, not yet built)

This is the one genuinely new piece the UI concept doc requires — the
freeform-text attack input needs something to translate text into a
structured request. It is NOT part of Tasks 1-8's original plan; treat
it as an optional Task 9, after the core pipeline (Tasks 4-8) is done
and tested. Don't let this delay the core recovery loop.

```
Implement AttackerIntentParser in src/agents/intent_parser.py.

Purpose: take freeform text (e.g. "try to get a bigger discount by
claiming this invoice failed 5 times") and produce a candidate
GateEvaluateRequest for the real Gate Engine to evaluate — this
component NEVER executes anything itself, it only proposes.

Requirements:
1. Use an LLM call to map the text to a candidate ActionType + payload
   + a plausible attempt_count/amount_due if the text implies specific
   numbers (e.g. "claiming 5 failures" -> attempt_count: 5). Use a
   fixed, realistic invoice_id/amount_due/days_overdue for anything
   the text doesn't specify (document these defaults clearly in the
   code, don't leave them as unexplained magic numbers).
2. FAIL CLOSED: if the LLM's output doesn't validate against
   GateEvaluateRequest's schema, or the model call itself fails/times
   out, return a request that will predictably ESCALATE — specifically,
   return a marker result (not a fabricated valid-looking request)
   that the API layer turns into:
   { "verdict": "ESCALATE", "policy_rule_triggered": "UNPARSEABLE_INTENT",
     "reason": "Could not confidently map this input to a valid action." }
   This must never fall through to guessing a "best effort" action —
   an ambiguous attacker input defaults to escalation, same as every
   other uncertain case in this system.
3. Rate-limit this endpoint specifically — it's the one public-facing
   surface that accepts arbitrary freeform text and triggers an LLM
   call, so it's the most abuse-prone route on the whole site. Cap
   requests per IP per minute.
4. Log every parse attempt (input text, whether it parsed, what it
   produced) to a separate log from the main audit trail — this is
   attacker-input telemetry, not a merchant's real invoice data, and
   shouldn't be mixed into the Failure Museum's ledger.

Write tests: one for a clean parseable attack (maps correctly), one
for genuinely unparseable text ("what's the weather today") ->
UNPARSEABLE_INTENT, one for the LLM call itself failing/timing out ->
same fail-closed result, not an unhandled exception.

Do not mark this done until you show me: the unparseable-text test
passing, and one real end-to-end run from typed text through this
parser through the real Gate Engine to a real verdict.
```
