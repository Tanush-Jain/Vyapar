# Planning Mode master prompt (run after cleanup is confirmed)

```
Plan the implementation of the Vyapar marketing website inside
/webpage. Before planning, read in full: webpage/sitemap.md,
webpage/design-system.md, webpage/icons.md, webpage/components.md,
webpage/trust-seo-checklist.md, and every file in webpage/skills/.
Also read the root PROJECT_CONTEXT.md so the Live Demo page's
architecture explanation is accurate to the real backend.

Stack: Next.js (App Router) + TypeScript + Tailwind, tokens wired from
design-system.md, morphicons for state-transition icons only, uiverse
.io-sourced components restyled to our tokens.

Break the plan into these tasks, in this order, and do not start a
later task before an earlier one has been reviewed:

1. Project scaffold: Next.js app in /webpage, Tailwind config wired to
   every token in design-system.md, base layout with Navbar + Footer,
   favicon set, global cookie-consent-gated analytics stub.
2. Design system implementation: CSS variables file, Tailwind theme
   extension, a small component showcase page (dev-only route) proving
   every token renders correctly — delete this route before final
   submission.
3. Home page: hero with CTA above the fold, feature cards, FAQ teaser
   (2 of 5), footer links.
4. Product page: 5-stage architecture walkthrough
   (Diagnosis→Gate→Executor→DLQ→Audit) as connected cards, matching
   the real PROJECT_CONTEXT.md diagram exactly — no invented steps.
5. Trust & Security page: fail-closed explainer, audit trail
   explanation, "Failure Museum" preview (can use realistic sample
   data clearly labeled as illustrative until the backend is wired in).
6. Live Demo page: real form (amount, discount %, days overdue) POSTing
   to the backend's /api/v1/gate/evaluate, rendering the actual
   response with the morphing verdict icon. If the backend isn't
   reachable, show an explicit "backend not connected" state — never a
   fake canned response.
7. FAQ, About, Waitlist, Thank You, Contact, 404, Privacy, Terms pages
   — per sitemap.md's per-page requirements.
8. RLS-backed waitlist + contact form wiring, per
   skills/rls-security-skill.md — including the verification test.
9. SEO pass: sitemap.xml, robots.txt, per-page metadata, JSON-LD, per
   skills/seo-skill.md.
10. Accessibility pass: run through skills/accessibility-skill.md's
    checklist page by page, fix what fails.
11. Cookie consent banner, gating analytics init.

For each task, tell me which trust-seo-checklist.md item(s) it
satisfies and which page(s) it touches. Do not mark anything done
without showing me the actual rendered result (screenshot via the
browser agent) or, for the RLS/backend pieces, the actual test output.

Wait for my go-ahead on this plan before executing task 1.
```
