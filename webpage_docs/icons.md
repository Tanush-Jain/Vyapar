# Icons — morphicons

```
npm install morphicons
```

morphicons (`morphicons/react` for our stack) morphs one stroke-based
SVG icon into another with spring physics — single `MorphIcon`
component, no from/to pairs needed, just swap the `icon` prop. It
consumes Lucide-style icon **data**, not the `lucide-react` components,
so import icon data from the vanilla `lucide` package.

```tsx
import { MorphIcon } from "morphicons/react";
import { Menu, X } from "lucide"; // data, not components

<button onClick={() => setOpen(o => !o)} aria-expanded={open}>
  <MorphIcon icon={open ? X : Menu} spring="snappy" />
</button>
```

**Rule for this project: morphicons is for STATE TRANSITIONS only** —
an icon that means something different before and after a user action.
Do not use it for static decorative icons; use plain Lucide/Iconoir SVGs
for those (lighter, no morph overhead needed).

---

## Where morphicons is actually used (and why each one is a state transition, not decoration)

| Location | Morph pair | Trigger | Why this qualifies |
|---|---|---|---|
| Nav bar (mobile) | `Menu` ↔ `X` | Menu open/close | Classic state transition |
| Theme/section toggle (if used) | `Sun` ↔ `Moon` | Toggle | State transition |
| **Live Demo verdict card** | `ShieldQuestion` → `ShieldCheck` / `ShieldAlert` / `ShieldX` | Gate Engine returns ALLOW / ESCALATE / BLOCK | **The single most important icon on the site** — the verdict IS the product; morphing it live reinforces "this actually ran," not a static illustration |
| FAQ accordion | `ChevronDown` ↔ `ChevronUp` | Expand/collapse | State transition |
| Waitlist submit button | `ArrowRight` → `Check` | Form submit success | Confirms the action happened |
| Cookie consent | `Cookie` → `Check` | Accept clicked | Confirms the action happened |
| Contact form submit | `Send` → `Check` | Form submit success | Same pattern, consistent language site-wide |

## Verdict icon spec (the important one)

```tsx
import { MorphIcon } from "morphicons/react";
import { ShieldQuestion, ShieldCheck, ShieldAlert, ShieldX } from "lucide";

const verdictIcon = {
  pending: ShieldQuestion,
  ALLOW: ShieldCheck,
  ESCALATE: ShieldAlert,
  BLOCK: ShieldX,
};

<MorphIcon
  icon={verdictIcon[verdict]}
  spring="bouncy"
  aria-label={`Gate verdict: ${verdict}`}
/>
```

Color the icon via `--color-allow` / `--color-escalate` / `--color-block`
from `design-system.md` — the morph plus the color change together are
what sell "this is a real decision," not just a nice animation.

## Static icon set (non-morphing, use plain Lucide SVGs)

Feature icons on Home/Product: `ShieldCheck` (gate), `FileText` (audit
log), `RotateCw` (recovery/retry), `Users` (merchants), `TrendingUp`
(recovery rate), `Lock` (RLS/security), `Clock` (stopping rules).

All icons — morphing or static — require an `aria-label` or
`aria-hidden="true"` if purely decorative next to labeled text. No
unlabeled icon-only buttons anywhere on the site.
