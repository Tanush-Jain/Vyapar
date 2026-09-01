# Components — sourced and restyled from uiverse.io/elements

uiverse.io is a library of individual community-submitted CSS/Tailwind
components (buttons, cards, loaders, inputs, forms, patterns, tooltips,
checkboxes, switches, radio buttons) under MIT license — copy the code,
then restyle every color/shadow/radius value to match
`design-system.md`'s tokens. Do not use their default colors as-is;
that's what makes it look like a template instead of Vyapar.

Category browse URLs (real, verified):
- https://uiverse.io/buttons
- https://uiverse.io/cards
- https://uiverse.io/loaders
- https://uiverse.io/inputs
- https://uiverse.io/forms
- https://uiverse.io/patterns
- https://uiverse.io/tooltips
- https://uiverse.io/checkboxes
- https://uiverse.io/switches
- https://uiverse.io/radio-buttons

When browsing, filter toward the `#neumorphism` and `#gradient` tags —
those are the closest existing aesthetic to "Shadow Light."

---

## Component sourcing per page

| Page | Component type | Source category | Restyle notes |
|---|---|---|---|
| Home | Primary CTA button | `/buttons`, neumorphism-tagged | `--color-primary`, `--radius-sm`, `--shadow-low`→`--shadow-medium` on hover |
| Home | Feature cards (3-4 up) | `/cards` | White surface, `--shadow-low`, `--radius-md` |
| Home | Background pattern (hero) | `/patterns` | Very subtle — Prussian Blue at <5% opacity, not decorative noise |
| Product | Step-by-step diagram cards | `/cards` | Numbered, connected with a line — represents the 5-stage pipeline |
| Trust & Security | Loader/spinner for "live audit log" demo snippet | `/loaders` | Recolor to `--color-primary`; keep it subtle, this page is about trust not flash |
| Live Demo | Form inputs (amount, discount %, days overdue) | `/inputs`, `/forms` | `--radius-sm`, focus-visible ring per design-system.md §5 |
| Live Demo | Verdict result card | `/cards` (high-elevation variant) | `--shadow-high`, border color = verdict semantic color |
| FAQ | Accordion | none needed — build directly, paired with morphicons chevron | — |
| Waitlist | Email input + submit button | `/inputs`, `/buttons` | Single-line, no unnecessary fields |
| Contact | Full form | `/forms` | Name, email, message only — no scope creep |
| Cookie consent | Banner + toggle switches (if granular consent offered) | `/switches` | Keep it to accept/reject only for v1, no granular categories yet |
| Site-wide | Tooltips on jargon (e.g. "fail-closed", "RLS") | `/tooltips` | Used on Trust & Security page specifically, for non-technical visitors |

## Rule for Antigravity when sourcing

```
When you pick a uiverse.io component, paste its source, then rewrite
every hardcoded color/shadow/border-radius value to reference the CSS
variables in design-system.md — never leave uiverse's default palette
in the final code. Show me the before/after diff of the restyle so I
can confirm nothing was missed.
```
