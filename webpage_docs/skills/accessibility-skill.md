# Skill: Accessibility

Load this whenever a task touches markup, images, forms, or interactive
components.

## Baseline (every page, every component)
- Every `<img>`: `alt=""` if purely decorative (intentional, not a
  missing attribute), otherwise a description of content/function, not
  the filename
- Every icon-only interactive element (e.g. mobile menu toggle) has an
  `aria-label` — icons alone are never sufficient for screen readers
- Color contrast: text vs. background must meet WCAG AA (4.5:1 normal
  text, 3:1 large text) using design-system.md's actual token values —
  check `--color-text-muted` on `--color-bg` specifically, it's the
  most likely one to fail
- Every interactive element reachable via Tab, in a logical order
  matching visual order
- Visible focus state on every focusable element — never
  `outline: none` without a replacement focus style (design-system.md
  §5 defines it)
- Forms: every input has an associated `<label>` (not just a
  placeholder — placeholders disappear on input and don't count)
- Headings: one `<h1>` per page, no skipped levels (`h2` doesn't jump
  to `h4`)

## The Live Demo page specifically
This page has the most interactive surface area on the site — verify:
- The verdict result (ALLOW/BLOCK/ESCALATE) is announced to screen
  readers via `aria-live="polite"` when it updates, not just shown
  visually via color/icon
- Form validation errors are associated with their field via
  `aria-describedby`, not just shown as floating text

## Cookie consent banner
- Must be dismissible via keyboard (Accept/Reject both reachable and
  activatable without a mouse)
- Must not trap focus in a way that blocks the rest of the page if the
  user tabs past it
