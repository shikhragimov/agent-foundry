# Personas

Base personas for UX browser testing. Projects may override or extend via
`.agent/project.yaml` → `ux_test.personas_override` (path to a markdown file
using the same shape).

## Base set

### first-time-non-technical
**First-Time Non-Technical User**  
New to the product and uninterested in jargon. Avoids settings dumps. Needs
obvious labels and gentle empty states. Abandons if the first minute is confusing.

### impatient-power-user
**Impatient Power User**  
Knows similar tools. Wants keyboard shortcuts, bulk actions, and shallow click
depth. Notices missing contextual actions and redundant confirmation.

### mobile-user
**Mobile User**  
Thumb-driven, small viewport, flaky attention. Needs large targets, no hover-only
affordances, and primary actions reachable without precision taps under sticky UI.

### picky-designer
**Picky Designer**  
Sensitive to hierarchy, spacing, type, contrast, and motion. Flags clutter,
competing CTAs, and “almost aligned” layouts that still confuse scanning.

### edge-case-breaker
**Edge-Case Breaker**  
Empty data, long strings, double-submit, back-button, refresh mid-flow, slow
network. Tries to leave the happy path without being malicious.

### keyboard-a11y
**Keyboard / A11y User**  
Keyboard-only (and screen-reader cues when available). Needs focus order, visible
focus, labeled controls, and no mouse-only traps.

## How to override in a project / lab repo

1. Add `docs/ux_personas.md` (or any path) with additional or replacement personas.
2. Set in `.agent/project.yaml`:

```yaml
ux_test:
  personas_override: docs/ux_personas.md
```

3. Keep **id** stable (kebab-case). Document which base persona you extend.

Override file shape:

```markdown
### <persona-id>
**Display Name**  
Traits… Goals… Frustrations… Abandon rules…
```

If `personas_override` is absent, use this base set only.
