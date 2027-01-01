---
name: ux-test-hard
description: >-
  Plans multi-persona browser UX/UI test suites and critiques structured run
  logs into severity-ranked audits (click depth, flow friction, missing
  contextual shortcuts, hidden controls, animation jank, hierarchy). Optionally
  files tracker tasks. For strong/frontier models. Use when the user invokes
  /ux-test-hard or asks to plan or critique browser UX tests. Do not use for
  static design/mockup review (use /ui-ux), step-by-step browser execution
  (use /ux-test-lite), or multi-variant synthetic A/B* (use /ui-ab-test).
disable-model-invocation: true
---

# UX Test Hard

Invoke: **`/ux-test-hard`**

Hand off: static design/mockup review → `/ui-ux`; browser step execution →
`/ux-test-lite`; multi-variant synthetic A/B* → `/ui-ab-test`; alignment
audit → `/auditor`.

**Planning and critique** for browser UX/UI testing. Pair with `/ux-test-lite`
(lightweight/VLM runners). Default browser stack for runners:
**Playwright MCP (`@playwright/mcp`) + Chrome Headless Shell** — see
`references/playwright-mcp.md`. For matched multi-variant comparisons with
blind judging, prefer `/ui-ab-test` (this skill still supplies personas,
scenario expansion, critique, and tracker filing). Do not drive the browser
here unless the user explicitly asks this skill to both plan and run.

Modes (pick from chat; default = plan if no run logs, else critique):

| Mode | When | Output |
|------|------|--------|
| **plan** | New suite / refresh scenarios | Expanded multi-persona suite |
| **critique** | Run logs + screenshots from runners | Severity-ranked UX/UI audit |
| **track** | After critique (or with it) | Optional tracker tasks |

## Bindings

Read **only** `.agent/project.yaml` → `ux_test` (shared with `/ux-test-lite`).

| Key | Meaning | Fallback |
|-----|---------|----------|
| `base_url` | App under test | chat → ask once |
| `requirements` | Product goals / AC | `docs/requirements.md` if present |
| `ui` | UI decision doc | `docs/ui.md` if present |
| `meta_scenarios` | Project meta-scenarios | `docs/ux_meta_scenarios.md` if present |
| `personas_override` | Project personas file | skill `references/personas.md` |
| `suite_output` | Planned suite path | `reports/ux_test_suite.md` |
| `critique_output` | Critique report path | `reports/ux_critique.md` |
| `run_logs_dir` | Runner log directory | `reports/ux_runs` |
| `browser` | Driver id | `playwright_mcp` (Chrome Headless Shell) |
| `playwright_mcp_config` | Optional path to MCP config JSON | `config/playwright-mcp/mcp.chromium-headless.json` if present |
| `tracker` | `markdown` / `github` / `dead_simple_manager` | `markdown` |
| `tracker_project` | DSM project slug / GitHub `owner/repo` | detect or ask if filing |

Do not load other YAML sections. Expand reads only when blocked.

## Plan mode

1. Read binding keys above + meta-scenarios + requirements/UI docs if present.
2. Load `references/personas.md` and `references/proto-scenarios.md`.
3. Expand project **meta-scenarios** (goal + expected outcome + constraints)
   into concrete scenarios per `references/scenario-format.md`. Combine with
   universal proto-scenarios relevant to this product — do not dump the whole
   catalog blindly.
4. Assign **persona × scenario** pairs. Prefer coverage of: first-time
   orientation, primary CTA, click depth / contextual shortcuts, hidden
   controls, empty/loading/error, desktop + mobile, animation smoothness.
5. Write `suite_output`: ordered runnable cases for `/ux-test-lite` (one
   persona + one concrete scenario per case). No brittle CSS selectors.
6. Ask only when base URL, critical user goal, or tracker target is ambiguous.

## Critique mode

1. Ingest structured run logs from `run_logs_dir` (and paths named in chat):
   click paths/counts, a11y snapshots / refs used, screenshots, console/network
   errors, optional video/trace paths, animation observations,
   pass/stuck/abandon outcomes.
2. Evaluate explicitly:
   - **Click depth** to each goal (count + path)
   - **Flow friction** (dead ends, re-navigation, modal traps)
   - **Missing contextual shortcuts** (e.g. forced 4-level drill into a parent
     collection to share a node instead of a direct **Share node** control in
     the node view)
   - Hidden / obscured / unreachable controls
   - Broken or janky animations; missing interaction feedback
   - Visual hierarchy and density defects that block the goal
3. Severity: **Critical** / **Major** / **Minor** / **Info**. Each finding:
   evidence (log path, click trail, screenshot) + concrete fix.
4. Write `critique_output`. Report-first — do not implement UI fixes here.

## Track mode

Optionally file actionable bug/UX tasks per `references/trackers.md` using the
bound `tracker`. One issue per distinct finding (or tight cluster). Link back
to critique report + run-log evidence. Skip filing if the user declines.

## References (read when needed)

- `references/proto-scenarios.md` — universal web UX proto-scenarios
- `references/scenario-format.md` — meta vs concrete scenario authoring
- `references/personas.md` — base personas + project overrides
- `references/trackers.md` — DSM MCP / GitHub Issues / Markdown filing
- `references/playwright-mcp.md` — default Playwright MCP + headless shell
- `references/runtimes.md` — runtime pairing + install pointers

## Autonomy

- Write suite and critique reports.
- File tracker tasks only in **track** mode or when asked.
- No app/presentation code unless the user explicitly asks after the report.
- No commits.

## Result

```text
Status: planned | critiqued | tracked | blocked-questions
Findings: suite size / severity counts / top issues
Actions: paths written; tracker ids if filed
Verification: coverage vs goals; evidence strength
Remaining blockers
Confidence
```
