# Vyapar — Website Sitemap, Workflows & Product Type

## Product type
This is a **pre-launch SaaS marketing site** for Vyapar, not the operator
dashboard itself (that's a separate internal tool). Primary goal: convert
a Razorpay judge or an interested merchant into a waitlist signup, and
make the trust/audit story (the actual differentiator) impossible to miss.

Primary conversion: **waitlist signup**
Secondary conversion: **try the live Gate Engine demo**
Tertiary conversion: **contact / investor interest**

---

## Full page list

| # | Page | Route | Purpose |
|---|---|---|---|
| 1 | Home | `/` | Hook + hero + CTA above the fold + social proof + feature overview |
| 2 | Product (How It Works) | `/product` | Diagnosis → Gate → Executor → Audit walkthrough with real architecture diagram |
| 3 | Trust & Security | `/trust` | Deep-dive on fail-closed guarantee, audit trail, "Failure Museum" — the standout page |
| 4 | Live Demo | `/demo` | Interactive playground hitting the real `/api/v1/gate/evaluate` endpoint |
| 5 | About | `/about` | Founder story, team photo, mission |
| 6 | FAQ | `/faq` | 5 FAQs, SEO-friendly, schema.org FAQPage markup |
| 7 | Waitlist | `/waitlist` | Email capture form |
| 8 | Thank You | `/thank-you` | Post-signup confirmation, redirect target only (not linked in nav) |
| 9 | Contact | `/contact` | Contact form + direct email |
| 10 | Privacy Policy | `/privacy` | Required for cookie consent + waitlist data collection |
| 11 | Terms | `/terms` | Standard SaaS terms |
| 12 | 404 | (catch-all) | Custom, on-brand, links back to Home + Waitlist |

Team is a **section inside About**, not a separate page — solo founder,
a dedicated Team page would be empty and hurt more than help.

---

## Navigation structure

**Top nav (all pages):** Logo · Product · Trust & Security · Demo · FAQ · [Join Waitlist — CTA button]
**Footer (all pages):** About · Contact · Privacy · Terms · social links · sitemap links (SEO)
**Breadcrumbs:** shown on every page except Home — `Home / Product`, `Home / Trust & Security`, etc.

---

## Key end-to-end workflows

### Workflow A — Judge/visitor evaluation path (primary)
`Home → Product → Trust & Security → Live Demo → Waitlist → Thank You`
This is the path a Razorpay judge is most likely to take. Trust &
Security must be reachable within 2 clicks from Home — this is not a
secondary page, it's the pitch.

### Workflow B — Live Demo interaction (the "wow" moment, must be real)
1. Visitor lands on `/demo`.
2. Sees a pre-filled example: an overdue invoice + a proposed action
   with a discount above policy ceiling.
3. Clicks "Run through the Gate" — this fires a real request to
   `POST /api/v1/gate/evaluate` (not a canned animation).
4. Sees the verdict (BLOCK), the reason, and the morphed icon
   transition (shield-alert → shield-x).
5. Can edit the discount value and re-run to see ALLOW vs BLOCK change
   live — this is the single most convincing interaction on the site.
6. CTA below the demo: "This is what runs before every action. Join
   the waitlist to see the full system."

### Workflow C — Waitlist signup
1. Email input on `/waitlist` (also embeddable as a footer/hero form).
2. Submit → Supabase/Postgres insert via an RLS-protected, insert-only
   public policy (see `skills/rls-security-skill.md`).
3. Redirect to `/thank-you`.
4. Thank-you page includes a share-on-X/LinkedIn prompt and a link
   back to `/demo` (keep them engaged, don't just say "bye").

### Workflow D — First-visit cookie consent
1. Banner appears on first visit (any page), before analytics fires.
2. Accept/Reject — analytics (Section 5) only initializes after
   Accept. Reject persists the choice and doesn't nag again for 30
   days.

### Workflow E — 404 recovery
Broken/mistyped URL → custom 404 with the Vyapar visual identity intact
(not a bare framework default) → two CTAs: "Back to Home" and "Join
Waitlist" — never a dead end.

---

## SEO/analytics workflow (site-wide)
- Every page: unique `<title>`, unique meta description, canonical URL.
- `sitemap.xml` + `robots.txt` generated at build time.
- JSON-LD structured data: Organization on Home, FAQPage on `/faq`.
- Site analytics (privacy-respecting, e.g. Plausible or Vercel
  Analytics) initialized only post-cookie-consent.
