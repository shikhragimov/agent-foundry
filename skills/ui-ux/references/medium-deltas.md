# Medium deltas

Apply the matching section after the core principles in `SKILL.md`.

## Game

- Playfield wins; HUD serves, never steals the frame.
- Separate **world feedback** (VFX, audio, unit poses) from **chrome** (bars,
  menus). Prefer diegetic signals when they stay readable.
- Readability at play speed: contrast, silhouette, motion telegraph for
  threats/affordances; fog/camera must not hide critical interactables unfairly
  unless that *is* the mechanic.
- Camera, selection, and targeting are UX — document framing and dead zones.
- No direct “command the unit” chrome if the product forbids it; levers must
  match the control model (flags, decrees, build, …).
- First minutes: teach through layout and feedback, not a wall of tutorial text.

## Web

- Branded pages: brand is a hero-level signal, not only nav text.
- Landing / promo: first viewport ≈ brand + one headline + one support line +
  one CTA group + one dominant image/plane. No stats strips, schedule chips,
  or promo stickers on the hero.
- Full-bleed hero by default for promotional surfaces; avoid inset media cards
  in the hero unless the design system requires them.
- Cards only when they hold a real interaction; otherwise prefer open layout.
- Desktop and mobile both must work; state breakpoints that change hierarchy.
- Expressive type with purpose; avoid default Inter/Roboto/Arial/system stacks
  for marketing surfaces unless the system already mandates them.

## Infographic / data viz

- One narrative arc: question → evidence → takeaway.
- Data-ink over decoration; every ink mark must earn its place.
- Chart type matches the question (rank, part-to-whole, change over time,
  correlation) — don’t default to fancy charts.
- Prefer direct labels over remote legends when space allows.
- Annotation > ornament; call out the point the reader should not miss.
- Scales, units, and comparisons must be honest (no truncated-axis tricks
  unless explicitly labeled and justified).
