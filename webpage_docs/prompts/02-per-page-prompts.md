# Per-page build prompts (Agent Manager tasks, after the plan is approved)

Each of these can be dispatched as an individual Agent Manager task.
Home, Product, and Trust & Security should go to a Senior agent (they
carry the pitch); FAQ/About/Contact/404/Privacy/Terms are Junior-safe
and parallelizable.

---

## Home (`/`) — Senior

```
Build the Home page per sitemap.md's Workflow A entry point.

Sections, in order:
1. Nav (sticky, morphicons Menu↔X on mobile, per icons.md)
2. Hero: headline stating the core one-liner from PROJECT_CONTEXT.md
   ("an autonomous B2B receivables recovery agent that must survive
   its own adversarial red-team engine before any financial action
   executes"), subheadline, primary CTA "Join the Waitlist" — must be
   visible without scrolling on a 360px-wide viewport, this is
   checklist item 3, verify it, don't assume it.
3. Trust strip: 3-4 short stat/claim chips (fail-closed, audit trail,
   bounded actions) — no fabricated numbers, use qualitative claims
   until real metrics exist.
4. Feature cards (sourced per components.md's Home row): Gate Engine,
   Audit Trail, Fail-Closed Guarantee, Idempotent Execution.
5. FAQ teaser: 2 of the 5 FAQs from /faq, "See all FAQs" link.
6. Footer per sitemap.md's footer spec.

Requirements: unique title/meta per skills/seo-skill.md, every image
has alt text per skills/accessibility-skill.md, every color/shadow
from design-system.md tokens only. Show me a screenshot via the
browser agent before marking done.
```

## Product / How It Works (`/product`) — Senior

```
Build the Product page. This must exactly match the 5-stage
architecture in the root PROJECT_CONTEXT.md — do not simplify or
invent stages.

Render as connected cards: Diagnosis Agent → Gate Engine → Executor →
DLQ (on Block/Escalate) → Audit Log & Replay. Each card: what it does,
in plain language (2-3 sentences max), pulled from PROJECT_CONTEXT.md's
Component Breakdown section, not reworded loosely.

Include the strict JSON schema example from PROJECT_CONTEXT.md Section
4B, rendered in --font-mono, as a real code block — this is a
credibility signal for a technical judge, don't cut it for space.

Breadcrumb: Home / Product. CTA above the fold linking to the Live
Demo. Show me a screenshot before marking done.
```

## Trust & Security (`/trust`) — Senior, this is the standout page

```
Build the Trust & Security page. Use the dark surface tokens
(design-system.md §6) for the hero specifically — this page should
visually signal "this is the serious part" the moment it loads.

Sections:
1. Hero: "Fail-closed, not fail-safe" or similar framing — explain in
   one paragraph why "defaults to ESCALATE on any failure" matters,
   pulled from PROJECT_CONTEXT.md Section 4B's Fail-Closed Guarantee.
2. The three-layer defense: hard policy bounds → adversarial red-team
   check → immutable audit log. One short section each.
3. "Failure Museum" preview: 2-3 example BLOCK/ESCALATE cases with
   plain-language reasons (use realistic sample data, clearly labeled
   "illustrative example" until real backend data is wired in — never
   presented as real historical data if it isn't yet).
4. Tooltips (per components.md) on jargon: "fail-closed", "RLS",
   "idempotent" — for non-technical visitors, especially any
   Razorpay business-side reviewer, not just engineers.
5. CTA to Live Demo: "See it block a bad action, live."

Breadcrumb: Home / Trust & Security. Show me a screenshot before
marking done.
```

## Live Demo (`/demo`) — Senior, must be real per Rules file #6

```
Build the Live Demo page per sitemap.md's Workflow B.

Form: amount_due, discount_percent, days_overdue, attempt_count —
matching PROJECT_CONTEXT.md's RecordContext/ProposedAction schema
fields exactly. Pre-fill with the over-cap example (10% discount, 5%
cap) so the first run demonstrates a BLOCK without the visitor needing
to guess an adversarial input.

On submit: real POST to /api/v1/gate/evaluate. Render the actual
response — verdict, policy_rule_triggered, reason — with the morphing
verdict icon per icons.md. If the request fails (backend not running),
show an explicit "Demo backend not connected — here's what a BLOCK
response looks like" fallback with a clearly-labeled static example,
never a silent fake success.

Add an aria-live="polite" region announcing the verdict change per
skills/accessibility-skill.md. Below the result: CTA to Waitlist.

Show me this actually working against a running local backend — run
both servers and demonstrate one ALLOW and one BLOCK case, screenshot
both.
```

## FAQ (`/faq`) — Junior

```
Build the FAQ page with exactly 5 FAQs (checklist item 4). Write real
questions a skeptical merchant or judge would actually ask — e.g. "What
happens if the AI is wrong?", "Can I set my own discount limits?",
"What data do you store?", "Is this connected to my Razorpay account
automatically or do I approve each action?", "What happens during an
outage?" — not generic filler FAQs.

Accordion UI with morphicons ChevronDown↔ChevronUp per icons.md.
Add FAQPage JSON-LD matching these exact 5 questions/answers per
skills/seo-skill.md — the structured data must match the visible
content exactly.
```

## About (`/about`) — Junior

```
Build the About page: founder story section (solo builder framing,
honest about it being a hackathon-born project with a real technical
foundation — reference Kelan/the red-team engine's actual track record
if numbers are available in the repo's other context docs), team photo
section (real photo, not a placeholder), mission statement.

Breadcrumb: Home / About.
```

## Waitlist (`/waitlist`) — Junior, coordinate with RLS skill

```
Build the Waitlist page: single email input, submit button with
morphicons ArrowRight→Check on success (per icons.md), inserting into
the RLS-protected waitlist table per skills/rls-security-skill.md
exactly. On success, redirect to /thank-you. On failure (duplicate
email, network error), show an inline error, not a silent failure.

CTA above the fold — this page's entire purpose is the form, don't
bury it below explanatory copy.
```

## Thank You (`/thank-you`) — Junior

```
Build the Thank You page. Not linked in nav (per sitemap.md). Confirms
signup, offers a share-on-X/LinkedIn prompt, and a link back to /demo
to keep the visitor engaged rather than ending the session cold.
```

## Contact (`/contact`) — Junior

```
Build the Contact page: name/email/message form, RLS-protected per
skills/rls-security-skill.md's contact_submissions policy, plus a
direct email fallback link. Breadcrumb: Home / Contact.
```

## 404 (catch-all) — Junior

```
Build a custom 404 page — on-brand (uses design-system.md tokens, not
a framework default page), short honest copy, two CTAs: "Back to Home"
and "Join the Waitlist." Never a dead end with no way forward.
```

## Privacy & Terms (`/privacy`, `/terms`) — Junior

```
Build standard Privacy Policy and Terms pages. Privacy must specifically
mention: what's collected via the waitlist/contact forms (email, name,
message), that RLS restricts read access, and the cookie consent
mechanism's behavior (analytics only after Accept, choice persisted 30
days). Keep both pages honest and specific to what this site actually
does — don't paste a generic boilerplate that claims things (like data
sales, which shouldn't be happening) that aren't true for this project.
```
