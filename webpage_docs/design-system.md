# Design System — "Shadow Light & Balboa"

**Assumption stated up front:** interpreting this as one cohesive light
theme — "Shadow Light" is the surface treatment (soft, layered ambient
shadows on a light canvas, not flat/skeuomorphic), "Balboa" is the name
for the type + color system layered on top. If you meant two separate
switchable themes, split Section 2 into `theme-shadow.css` and
`theme-balboa.css` — the token names below still work as the base for both.

Grounded in Razorpay's real public design language (Blade): **Dodger
Blue #0D94FB** as the primary action color, **Prussian Blue #012652**
for deep/institutional surfaces, subtle 4px-radius rounding, and a
3-tier shadow elevation system. We extend it, we don't clone their exact
UI — this is "Razorpay-themed," not a copy of razorpay.com.

---

## 1. Color tokens

```css
:root {
  /* Base surfaces — Shadow Light */
  --color-bg: #F7F9FC;
  --color-surface: #FFFFFF;
  --color-surface-raised: #FFFFFF;
  --color-border: #E4E9F2;

  /* Brand — grounded in Razorpay's real palette */
  --color-primary: #0D94FB;          /* Dodger Blue — CTAs, links, active states */
  --color-primary-hover: #0B7FDB;
  --color-ink: #012652;              /* Prussian Blue — headers, dark text, footer bg */
  --color-ink-soft: #1E3A5F;

  /* Balboa accent — warm counterpoint so it doesn't read as a blue clone */
  --color-accent: #E8A33D;           /* amber — used sparingly: badges, highlights */
  --color-accent-soft: #FBEBD1;

  /* Semantic (Gate verdicts — reused site-wide for consistency) */
  --color-allow: #1E9E6F;
  --color-block: #D64545;
  --color-escalate: #E8A33D;

  /* Text */
  --color-text: #0F1D2E;
  --color-text-muted: #5B6B82;
  --color-text-inverse: #F7F9FC;
}
```

## 2. Shadow system (the "Shadow Light" signature)

Three tiers only — do not invent a fourth. Shadows are cool-toned
(blue-tinted, not pure black) to stay consistent with the palette.

```css
:root {
  --shadow-low:    0 1px 2px rgba(1, 38, 82, 0.06), 0 1px 1px rgba(1, 38, 82, 0.04);
  --shadow-medium: 0 4px 12px rgba(1, 38, 82, 0.08), 0 2px 4px rgba(1, 38, 82, 0.06);
  --shadow-high:   0 12px 32px rgba(1, 38, 82, 0.12), 0 4px 8px rgba(1, 38, 82, 0.08);
}
```

Usage: cards = `--shadow-low` at rest, `--shadow-medium` on hover. Modals
and the Demo playground's verdict card = `--shadow-high`. Never stack
shadows beyond what a component's elevation tier calls for.

## 3. Radius & spacing

```css
:root {
  --radius-sm: 4px;   /* Razorpay's signature — buttons, inputs, badges */
  --radius-md: 8px;   /* cards */
  --radius-lg: 16px;  /* hero panels, modals */

  --space-1: 4px;  --space-2: 8px;  --space-3: 16px;
  --space-4: 24px; --space-5: 32px; --space-6: 48px; --space-7: 64px;
}
```

## 4. Typography ("Balboa" system)

```css
:root {
  --font-display: "General Sans", "Inter", system-ui, sans-serif; /* headings — geometric, confident */
  --font-body: "Inter", system-ui, sans-serif;                     /* body copy */
  --font-mono: "JetBrains Mono", "IBM Plex Mono", monospace;       /* JSON/audit log snippets — Blade's "developer-first" cue */
}
```

Scale: 12 / 14 / 16 / 20 / 24 / 32 / 48 / 64px. Headings use
`--font-display` at 600 weight. Body text 400 weight, 16px, 1.6 line
height minimum for accessibility.

## 5. Component states (applies across all uiverse-derived components)

- Rest → `--shadow-low`
- Hover → `--shadow-medium` + 1px `--color-primary` border tint
- Active/pressed → `--shadow-low`, translateY(1px)
- Focus-visible → 2px solid `--color-primary` outline, 2px offset — never remove focus rings for "aesthetics"
- Disabled → 40% opacity, no shadow, cursor not-allowed

## 6. Dark surfaces (used only for footer + Trust & Security hero, not global dark mode)

```css
:root {
  --color-dark-bg: #012652;      /* Prussian Blue */
  --color-dark-surface: #0A3868;
  --color-dark-text: #F7F9FC;
}
```

Use this for the footer and the Trust & Security page's hero section
specifically — it signals "this is the serious/security part" without
requiring a full dark-mode toggle build.
