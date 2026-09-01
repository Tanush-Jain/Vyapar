# Skill: Design Tokens Enforcement

Load this whenever a task adds or restyles any visual component.

The single source of truth is `design-system.md` in this folder. This
skill exists to catch drift, not to redefine anything.

## Before writing any CSS/Tailwind config
1. Check if the color/shadow/radius/spacing value you need already
   exists as a token in design-system.md.
2. If yes, use the CSS variable — never hardcode the raw value even if
   it's "just this once."
3. If no, stop and flag it in your task response: "design-system.md
   doesn't define X, I need Y — should I add it as a new token or use
   an existing one?" Do not silently invent a value.

## Tailwind config wiring
Map every token from design-system.md into `tailwind.config.ts`'s
`theme.extend` so components use `bg-primary`, `shadow-low`,
`rounded-sm` etc. — never raw arbitrary values like `bg-[#0D94FB]` in
component code once the token exists.

## Red flags to catch in your own output before calling a task done
- A hex code anywhere outside `design-system.md` or the generated
  Tailwind config
- A `box-shadow` value that isn't one of the three defined tiers
- A border-radius that isn't `--radius-sm/md/lg`
- A font-family declaration that isn't `--font-display/body/mono`
