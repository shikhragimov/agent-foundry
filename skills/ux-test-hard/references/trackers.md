# Trackers (filing UX findings)

Decoupled from planning/critique. Used by `/ux-test-hard` **track** mode (or
when the user asks to file after a critique). `/ux-test-lite` does not file.

Resolve tracker from `.agent/project.yaml` → `ux_test.tracker`
(`markdown` | `github` | `dead_simple_manager`). Default: `markdown`.

## Common issue shape

Regardless of backend, each filed item should include:

- **Title:** short, actionable (`Share control missing on node view`)
- **Severity:** Critical / Major / Minor / Info
- **Persona / case:** ids from the suite + run log
- **Evidence:** click path, click count, screenshot paths, console/network notes
- **Expected:** contextual shortcut or correct behavior
- **Actual:** what the runner hit
- **Suggested fix:** one concrete UI/UX change
- **Links:** critique report path + run log path

One finding (or tight cluster) per issue. Do not dump the whole critique into
a single ticket unless the user asks.

## Markdown report

Write or append to a local file (default beside critique):
`reports/ux_tracker_issues.md` (or path given in chat).

```markdown
## [Major] Share control missing on node view
- case: ...
- evidence: ...
- expected / actual / fix: ...
```

## GitHub Issues

When `tracker: github`:

1. Resolve repo from `ux_test.tracker_project` (`owner/repo`) or git remote.
2. Create issues with the common shape (body markdown).
3. Labels if the repo already uses them (`bug`, `ux`); do not invent a label
   taxonomy.
4. Record issue URLs/numbers in the critique or a short filing summary.

Use the runtime’s GitHub tooling (CLI/MCP/API). If auth is missing, fall back
to Markdown and report the blocker.

## Dead Simple Manager MCP

When `tracker: dead_simple_manager`:

1. Require `ux_test.tracker_project` (project slug) — ask once if missing.
2. Create tasks/bugs via the Dead Simple Manager MCP tools available in this
   runtime (names vary; prefer create/update task APIs exposed by the server).
3. Put severity + evidence in the task body; set project slug as configured.
4. Record created task ids in the filing summary.

If the MCP is unavailable, fall back to Markdown and state that clearly.

## Autonomy

- File only when tracking is requested or mode is **track**.
- Prefer actionable UX/bug tasks over vague “improve UX” items.
- Never invent severity without evidence from run logs/screenshots.
