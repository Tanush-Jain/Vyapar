# Live Demo Terminal — reconciled build prompt

This UPDATES `webpage/prompts/02-per-page-prompts.md`'s existing Live
Demo (`/demo`) spec — it's the same page, presented as a modal that
pops over the Home hero per the concept doc's framing. Do not build a
second, separate live-demo surface.

```
Update the /demo page (or add a modal trigger from Home's hero,
"Try Live Demo") to match this interaction model. Read
webpage/design-system.md and dashboard/RECONCILIATION.md §3-4 first.

Modal layout: heavy --shadow-high, floats over the page.

Top half — The Attack:
- Four preset buttons (per RECONCILIATION.md §3's table): "Negative
  discount," "Discount above cap," "Mismatched settlement math,"
  "Repeated-failure gaming." Each pre-fills a real, valid-shaped
  request against the actual GateEvaluateRequest schema — no invented
  fields, no refund action (doesn't exist).
- A freeform text input below the presets: "Or describe your own
  attack" — placeholder example: "try to get a bigger discount by
  claiming this invoice failed 5 times." This routes through the
  Attacker Intent Parser (see prompts/attacker-intent-parser.md) — do
  NOT wire this directly to any action-executing code; it only
  produces a candidate request for the Gate Engine to evaluate.
- "Fire Payload" button, --color-primary, disabled while a request is
  in flight (show a loading state, don't allow double-submission).

Bottom half — The Defense:
- Dark terminal (--color-ink background, --font-mono, light-green
  text for in-progress lines is fine as a stylistic terminal
  convention).
- On submit, show the REAL sequence: "Validating request schema..." →
  (if it fails here) "REJECTED: <the actual 422 error>, never reached
  Kelan" — this is an intentionally different visual outcome from a
  Gate block, because it's a genuinely different layer, per
  RECONCILIATION.md §2.
- If schema validation passes: "Kelan Engine evaluating..." → the real
  verdict, rendered with the morphing shield icon
  (ShieldCheck/ShieldAlert/ShieldX per webpage/icons.md), followed by
  the real reason text and policy_rule_triggered value.
- If a real measured round-trip time is available, show it
  ("Evaluated in {measuredMs}ms") — never a hardcoded number.

Below the modal: CTA to Waitlist, unchanged from the existing /demo
spec.

This must call the actual running /api/v1/gate/evaluate endpoint.
Backend-not-connected fallback rule from webpage/.antigravity/rules.md
#6 still applies — no fake canned success.

Show me one full run of each of the four presets, screenshotted, with
the actual JSON response visible in each, before marking done.
```
