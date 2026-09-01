# Trust & SEO Checklist — mapped to implementation

Every item below must be traceable to a specific file/component when
Antigravity reports a task as done — "we have a nav bar" is not done,
"Navbar.tsx exists, is in the layout, and links resolve" is done.

| # | Item | Page(s) | Implementation |
|---|---|---|---|
| 1 | Custom 404 page | catch-all route | On-brand illustration (not framework default), CTAs to Home + Waitlist |
| 2 | Breadcrumbs | All except Home | `Home / Product`, `Home / Trust & Security`, etc., with schema.org BreadcrumbList markup |
| 3 | CTA above the fold | Home, Product, Trust & Security | "Join the Waitlist" button visible without scrolling on all viewport sizes ≥360px wide |
| 4 | 5 FAQs | `/faq` (dedicated page) | schema.org FAQPage JSON-LD; also surface top 2 on Home as a teaser |
| 5 | Thank you page | `/thank-you` | Not in nav, only reachable via waitlist/contact redirect; includes share prompt + link back to `/demo` |
| 6 | Alt text on images | Site-wide | Every `<img>` and decorative SVG gets `alt=""` (empty, intentional) or descriptive alt — never missing. Lint-enforced, not manual-only |
| 7 | Real reviews | Home | **Do not fabricate.** If no real reviews exist yet, use a "Trusted by builders who value X" statement instead — a fake review is a worse trust signal than none, especially for a fraud-adjacent product |
| 8 | Unique page titles | Site-wide | Every route has a distinct `<title>` — no duplicated defaults |
| 9 | Navigation bar | Site-wide (layout) | Sticky, responsive, morphicons Menu↔X on mobile |
| 10 | Site analytics | Site-wide | Privacy-respecting tool (Plausible/Vercel Analytics), gated behind cookie consent Accept |
| 11 | Team photo | About (section, not separate page) | Real photo, not a placeholder avatar — solo founder, framed as founder story |
| 12 | RLS on all endpoints | Waitlist, Contact (Supabase/Postgres) | See `skills/rls-security-skill.md` — every table default-deny, explicit insert-only policies |
| 13 | SEO optimization | Site-wide | See `skills/seo-skill.md` — meta, sitemap.xml, robots.txt, canonical, JSON-LD |
| 14 | Waitlist page | `/waitlist` | Single email field, RLS-protected insert, redirects to Thank You |
| 15 | Cookie consent | Site-wide (banner) | Accept/Reject, analytics gated on Accept, choice persisted 30 days |
| 16 | About page | `/about` | Founder story + team photo section + mission |
| 17 | Contact page | `/contact` | Form (RLS-protected) + direct email fallback |
| 18 | Site favicon | Site-wide | Full favicon set (16/32/180/512px + `site.webmanifest`), not just a single `.ico` |

## Non-negotiable note on item 7

Given Vyapar's entire pitch is "honest metrics, no fabrication" — a
fake testimonial on the marketing site would directly contradict the
product's own thesis, and it's exactly the kind of thing a Razorpay
judge would notice and hold against the submission. Skip it or use a
real quote (even from a beta tester or mentor) — never a placeholder
name with invented praise.
