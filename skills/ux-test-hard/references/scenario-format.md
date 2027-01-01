# Scenario format

Two layers: **meta-scenarios** (project-authored) and **concrete scenarios**
(expanded by `/ux-test-hard` plan mode for `/ux-test-lite` to run).

## Meta-scenario (project / lab repo)

Author goals, not selectors. Keep stable across layout churn.

```markdown
### meta: <short-id>
- goal: <what the user is trying to accomplish>
- expected_outcome: <observable success>
- constraints: <auth state, data seeds, time budget, must-not>
- personas_hint: <optional persona ids>
- protos: <optional proto-scenario ids from proto-scenarios.md>
```

Rules:

- No brittle CSS/XPath/testid chains as the scenario contract.
- Name controls by **visible label / role / purpose** (“Share”, “New project”).
- Prefer product language from `docs/requirements.md` / `docs/ui.md`.

## Concrete scenario (expanded suite case)

One runnable case = one persona + one scenario.

```markdown
### case: <suite-id>
- persona: <persona id or name>
- viewport: desktop | mobile | both
- start_url: <url or path under base_url>
- goal: <same as meta, sharpened>
- expected_outcome: <observable>
- constraints: <...>
- max_clicks: <soft budget, optional>
- abandon_if: <stuck criteria / time / loops>
- notes_for_runner: <orientation hints, seed data — not selectors>
```

Suite file (`suite_output`) should list cases in run order with brief coverage
rationale (which proto / product goal each serves).

## Run log (written by `/ux-test-lite`)

Strict structure so critique stays mechanical. One file per case, e.g.
`reports/ux_runs/<suite-id>__<timestamp>.md` (or `.json` if the runtime prefers;
keep the same fields).

```markdown
# UX run log

## Meta
- case_id:
- persona:
- viewport:
- start_url:
- base_url:
- started_at:
- ended_at:
- runtime: <agent runtime name if known>
- browser_tool: playwright-mcp   # default; note if unavailable
- browser_engine: chrome-headless-shell

## Outcome
- status: pass | stuck | abandon
- reason: <one line>
- click_count_to_goal: <int or null if not reached>
- click_path:
  1. <control label/role> → <observed UI change>
  2. ...

## Verification
After each step, note whether UI change was confirmed:
- step N: verified | no-change-retry | stuck

## Screenshots
- desktop: <path>
- mobile: <path>
- extra: <paths>

## Defects observed (raw, no severity ranking required)
- hidden_or_unreachable: [...]
- missing_contextual_shortcut: [...]
- friction_or_re_navigation: [...]
- animation_or_feedback: [...]
- visual_hierarchy: [...]

## Console / network / DOM
- console_errors: [...]
- network_failures: [...]
- dom_notes: [...]

## A11y / keyboard (if persona or scenario requires)
- notes: [...]
```

Critique mode consumes these fields; do not omit `Outcome` or `click_path`.
