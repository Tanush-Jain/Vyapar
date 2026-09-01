# MerchantTrustConsole — build prompt

```
Build MerchantTrustConsole.jsx, the merchant-facing internal dashboard.
Read webpage/design-system.md for all tokens — do not introduce new
colors/shadows/radii. Read dashboard/RECONCILIATION.md first.

Layout, top to bottom:

1. Top nav: --color-ink (Prussian Blue) background, white Vyapar
   wordmark, left-aligned. Right-aligned: merchant account menu.

2. Impact strip — three metric cards, --radius-sm corners,
   --shadow-low at rest:
   - "Revenue Recovered" — large --font-display number in
     --color-ink, small Dodger Blue (--color-primary) upward trend
     line beneath it. PULL THIS FROM THE REAL METRICS ENDPOINT
     (pipeline.summarize()'s total_recovered) — never a hardcoded
     placeholder number once the backend is connected. Until then,
     show a clearly labeled "Sample data" badge on the card.
   - "Active Recovery Cases" — neutral styling, count of records
     currently in-flight (not yet resolved to a final status).
   - "Actions Blocked" — background --color-accent-soft, text
     --color-accent (per RECONCILIATION.md §1), framed as "prevented
     losses," pulling from the real blocked_count metric.

3. "Agent Policy Bounds" card — this is the editable UI for
   PolicyBounds (max_retries, max_discount_percent,
   auto_escalate_over_amount) from src/schemas/models.py. Field names
   in the UI must map 1:1 to the real schema fields — don't invent UI
   labels that don't correspond to an actual backend field.
   - Slider: Max Discount Ceiling, 0-25% range, active state in
     --color-primary
   - Slider: Max Retries, 0-10 range
   - Number input: Auto-escalate over amount (₹)
   - Saving this form should call a real endpoint that updates the
     PolicyBounds used by the Gate Engine for this merchant — if that
     endpoint doesn't exist yet, say so explicitly rather than saving
     to nowhere silently.

4. Recent invoices table — status column uses morphicons
   (webpage/icons.md pattern): ShieldCheck in --color-allow for
   "Settled", ShieldAlert in --color-accent for "Escalated to Human",
   ShieldX in --color-block for "Blocked". Pull real rows from the
   audit log's replay-by-invoice data, not mock rows, once Task 8
   (audit log) is wired in.

Accessibility: every slider has a visible numeric value next to it
(not just the handle position), every status icon has an aria-label
stating the status in words, not just the icon.

Show me a screenshot via the browser agent before marking done, and
tell me explicitly which cards/tables are pulling real data vs. still
showing a labeled sample-data placeholder.
```
