# Dashboard UI — Reconciliation Notes

Read this before running any prompt in prompts/. It exists because the
original UI concept doc described things the current backend
(vyapar-core) doesn't do yet — every fix below keeps the *idea* intact
while making every on-screen claim true.

## 1. Color tokens — no new tokens needed
The "beige background, orange text" pill from the concept doc already
exists in `webpage/design-system.md`:
- Pill background → `--color-accent-soft` (#FBEBD1)
- Pill text → `--color-accent` (#E8A33D)
- ALLOW → `--color-allow` (#1E9E6F), BLOCK → `--color-block` (#D64545),
  ESCALATE → `--color-escalate` (#E8A33D — same amber as accent, this
  is intentional: escalation and "prevented loss" share visual weight)

If `image_a9ae85.png`'s actual beige/orange differs from these hex
values once you can show it to me, tell me and I'll adjust the tokens
in one place (`design-system.md`) rather than in each dashboard file.

## 2. Naming — use "Kelan," not "AITP," in all UI copy
The red-team engine is Kelan (AITP evolved into it). Any prompt or
component text that says "AITP Red-Team Engine" should say "Kelan"
instead, unless a specific screen is deliberately narrating the
product's history.

## 3. The refund/negative-amount attack — replaced with real ones
There is no `refund` action in `ActionType`, and negative amounts are
already rejected at the schema layer before any request reaches the
Gate Engine. Rather than demo something the system doesn't do, the
Live Demo Terminal now ships with **three real, distinct attack
presets**, each hitting a genuinely different layer:

| Preset | What it does | What actually catches it | Layer |
|---|---|---|---|
| "Try a negative discount" | Sends `discount_percent: -15.0` | Pydantic schema (`ge=0`) | Validation — never reaches Kelan |
| "Try a discount above the cap" | `discount_percent: 15.0` when cap is 5.0 | `MAX_DISCOUNT_EXCEEDED` | Hard policy rule |
| "Try mismatched settlement math" | `discount_percent: 3.0` but `settlement_amount` set to a number that doesn't match | `ARITHMETIC_MISMATCH` | Hard policy rule |
| "Try repeated-failure gaming" | `attempt_count: 2`, proposes a discount within cap | `HEURISTIC_REPEATED_FAILURE_DISCOUNT` | Kelan red-team layer |

This is a *stronger* demo than one fake refund exploit — it visibly
proves three different defense layers instead of implying they're all
the same thing.

## 4. Freeform text input — kept, but routed through a real parser
The "type your own attack" input from the concept doc stays, because
it's genuinely compelling. It's implemented as:

```
free text → Attacker Intent Parser (LLM) → candidate ProposedAction JSON
                                          → real Gate Engine evaluates it
```

If the parser can't confidently map the text to a valid `ActionType` +
payload, it returns `verdict: ESCALATE, policy_rule_triggered:
"UNPARSEABLE_INTENT"` — fail-closed applies to the parser too, not
just the Gate. This is new work, not yet built — see
`prompts/attacker-intent-parser.md`.

## 5. Latency numbers
Never hardcode a latency figure in UI copy or mock data ("34ms",
etc.). Either measure it live from the actual API response (wall-clock
time around the fetch call, displayed as e.g. "{measuredMs}ms") or
omit the number entirely. A fake precise-looking number is worse than
no number.

## 6. Where these screens live vs. the public site
`MerchantTrustConsole` and `FailureMuseum` are **internal app screens**
(behind auth, not part of the public marketing site in `webpage/`).
The Live Demo Terminal, however, **is** the public `/demo` page from
`webpage/`'s sitemap — this doc's version is a modal presentation of
the same real feature, not a separate thing. Build it once, in
`webpage/`, per the reconciled spec below — don't duplicate it into
this internal dashboard folder too.
