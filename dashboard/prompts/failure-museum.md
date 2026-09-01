# FailureMuseum — build prompt

```
Build FailureMuseum.jsx, the admin/engineer-facing red-team audit
inspector. Read webpage/design-system.md for tokens and
dashboard/RECONCILIATION.md before starting — use "Kelan," never
"AITP," in any UI copy.

Layout: split-screen inspector, background --color-dark-bg (slightly
distinct from the merchant view's light canvas, on purpose — this
screen should feel like a SOC terminal).

Left pane — the ledger:
- Scrollable list of real audit log entries (from Task 8's audit log,
  read via its replay/query function — not mock data once that's
  wired in).
- Each entry: white card, --shadow-low, --color-primary left-border
  accent for ALLOW entries.
- A BLOCK or ESCALATE entry gets a --color-block or --color-accent
  left-border (2-3px, "unmissable" per the concept but via a real
  design token, not an arbitrary color) plus a pill using
  --color-accent-soft/--color-accent showing the
  policy_rule_triggered value verbatim (e.g. "BLOCKED:
  ARITHMETIC_MISMATCH") — use the real enum values from
  src/schemas/models.py, not invented labels like "ARITHMETIC EXPLOIT."

Right pane — the explainability timeline, rendered when an entry is
selected:
- Node 1 (Diagnosis): the real proposed_action.action_type and payload
  from that audit entry, shown as plain text.
- Node 2 (The Payload): the raw request JSON in a dark code block
  (--color-ink background, --font-mono) — the ACTUAL request that was
  evaluated, not a curated example.
- Node 3 (The Gate): a shield morphicon (ShieldCheck/ShieldAlert/
  ShieldX per verdict, from webpage/icons.md's verdict spec) plus the
  text "Kelan Engine verdict" and, ONLY if you have a real measured
  latency from the request (see RECONCILIATION.md §5), show it —
  otherwise omit the latency line entirely, do not invent a number.
- Node 4 (The Verdict): the real GateVerdictResponse JSON
  (verdict, policy_rule_triggered, reason) in another dark code block.

This whole pane should be driven by clicking a real ledger entry, not
a static mock — clicking a different entry re-renders the timeline
with that entry's actual data.

Show me a screenshot with a real BLOCK entry selected before marking
done, and confirm the JSON shown matches what pytest's audit log tests
actually produced for that entry (paste both side by side).
```
