# webpage/ — Vyapar Marketing Site Spec

Everything Antigravity needs to build the site is in this folder.
Read in this order the first time:

1. `sitemap.md` — pages, workflows, product type
2. `design-system.md` — "Shadow Light & Balboa" tokens (colors, shadows, type)
3. `icons.md` — morphicons usage, npm install, per-page mapping
4. `components.md` — uiverse.io sourcing per page
5. `trust-seo-checklist.md` — the 18-item checklist, mapped to implementation
6. `skills/` — loaded contextually by Antigravity: SEO, accessibility,
   design-token enforcement, Razorpay brand reference, component
   sourcing rules, RLS security
7. `.antigravity/rules.md` — the persistent system prompt for this workspace

## Build order

```
prompts/00-cleanup-existing-frontend.md   ← run first, review before confirming deletion
prompts/01-planning-mode-master-prompt.md ← run second, in Planning Mode, approve the plan
prompts/02-per-page-prompts.md            ← dispatch these as Agent Manager tasks once the plan's approved
```

## Note on the "Shadow Light and Balboa" theme name

This was interpreted as one cohesive light theme (soft ambient shadows
= "Shadow Light" surface treatment, "Balboa" = the type/color system
name) — see the assumption note at the top of `design-system.md`. If
that's not what was meant, the token structure still holds; just tell
me how to split it and I'll separate it into two theme files.
