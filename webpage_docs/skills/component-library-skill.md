# Skill: Component Library (uiverse.io)

Load this whenever a task needs a UI primitive (button, card, input,
form, loader, tooltip, switch).

## Process
1. Check `components.md` in this folder for the category mapping to
   the page you're building.
2. Browse the relevant uiverse.io category URL (all listed in
   components.md — real, verified URLs as of this writing).
3. Filter toward `#neumorphism` or `#gradient` tagged elements — those
   read closest to "Shadow Light."
4. Copy the source (MIT licensed, safe to use and modify).
5. Restyle every hardcoded value to reference design-system.md's
   tokens per skills/design-tokens-skill.md — do not ship uiverse's
   default colors.
6. Report which specific uiverse post you sourced from (URL) in your
   task response, so there's a record of what was adapted vs.
   built from scratch.

## What NOT to do
- Don't fabricate a uiverse.io URL you didn't actually browse — if you
  can't access the live site, build the component from the category's
  general style description in components.md instead and say so
- Don't import a component wholesale with unrelated dependencies it
  doesn't need (some uiverse posts include unnecessary wrapper divs or
  unused classes — trim them)
