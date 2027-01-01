---
name: ux-test-lite
description: >-
  Executes one assigned persona and one concrete browser UX scenario at a time
  with strict step-by-step playbook, mandatory post-step UI verification, and
  structured run-log telemetry for /ux-test-hard critique. Default browser:
  Playwright MCP (@playwright/mcp) + Chrome Headless Shell. For lightweight or
  local VLMs and fast cloud models. Use when the user invokes /ux-test-lite or
  assigns a browser UX run. Do not use for suite planning or critique (use
  /ux-test-hard), multi-variant synthetic A/B* (use /ui-ab-test), or static
  design review (use /ui-ux).
disable-model-invocation: true
---

# UX Test Lite

Invoke: **`/ux-test-lite`**

Hand off: suite planning / critique / tracker filing → `/ux-test-hard`;
multi-variant synthetic A/B* orchestration → `/ui-ab-test`; static
design/mockup review → `/ui-ux`.

**Browser execution only.** One **persona** + one **concrete scenario** per
run. Keep steps narrow and low-ambiguity so smaller / local models stay on
track.

**Default driver:** Playwright MCP (`@playwright/mcp`) + **Chrome Headless
Shell**. Read `references/playwright-mcp.md` before the first navigation.
Assume MCP is installed (`./scripts/install-playwright-mcp.sh` +
`config/playwright-mcp/` in the foundry repo).

## Bindings

Read **only** `.agent/project.yaml` → `ux_test` (shared with `/ux-test-hard`).

| Key | Meaning | Fallback |
|-----|---------|----------|
| `base_url` | App under test | chat / suite case → ask once |
| `run_logs_dir` | Where to write run logs | `reports/ux_runs` |
| `suite_output` | Planned suite (if assigning from file) | `reports/ux_test_suite.md` if present |
| `personas_override` | Project personas | skill `references/personas.md` |
| `browser` | Driver id | `playwright_mcp` |
| `playwright_mcp_config` | MCP config path (for humans/ops) | `config/playwright-mcp/mcp.chromium-headless.json` if present |

Ignore planning/critique/tracker keys. Do not load other YAML sections.

## Inputs (required)

Before acting, lock these from chat or the assigned suite case:

1. **Persona** — name + traits (see `references/personas.md`)
2. **Concrete scenario** — goal, expected outcome, constraints (see
   `references/scenario-format.md`)
3. **Start URL** — usually `base_url` (+ path if given)
4. **Viewport** — `desktop` and/or `mobile` as specified (default: both if the
   scenario says so; else desktop first)

If any of these are missing, ask once — then stop guessing.

## Strict playbook (Playwright MCP)

1. Ensure a **clean** browser context (`--isolated` or clear storage). Open
   start URL (`browser_navigate`). Confirm load via accessibility snapshot
   (title/landmark/main). Capture an initial screenshot when useful for
   vision evidence.
2. Embody the persona (patience, goals, a11y constraints). Do not invent
   product knowledge the persona would not have.
3. Pursue the scenario goal with the **fewest clear actions**:
   - Prefer **`browser_snapshot` / `browser_find`** (ARIA tree + refs) for
     navigation — token-cheap vs screenshot-every-step.
   - Use scoped snapshots (`target` / `depth`) on large pages.
   - Click/type by **ref** or role/name — never brittle CSS/XPath from the
     suite unless the scenario literally requires a named control.
   - Vision-heavy cases may add `browser_take_screenshot` and optional
     `vision` coordinate tools when a11y refs are missing.
4. **After every click, type, submit, navigate, or drag:**
   - Let the page settle; use the post-action snapshot and/or
     `browser_verify_*` when available.
   - **Verify state changed** (URL, visible text/role, focus, modal, list,
     disabled→enabled, error toast, etc.).
   - If nothing changed: retry once with a clearer target; then record
     **stuck**, capture screenshot + console/network, and stop or abandon.
5. Record every action in the click path (label/role/ref → result). Count
   clicks to the goal (or until stuck/abandon).
6. Capture **desktop and mobile** screenshots when the scenario requires both
   viewports (or when a defect is viewport-specific). Resize / device flags
   via MCP as needed.
7. Collect telemetry: `browser_console_messages`, failed
   `browser_network_requests`, hidden/obscured/unreachable controls,
   animation/feedback notes; optional video/trace paths (`devtools` cap).
8. End with outcome: **pass** / **stuck** / **abandon**. Write one structured
   run log under `run_logs_dir` using the schema in
   `references/scenario-format.md` (Run log section). Set
   `browser_tool: playwright-mcp` (+ headless-shell note).
9. Do **not** critique the suite or file tracker issues — hand logs to
   `/ux-test-hard`.

## Hard rules (stay on track)

- One persona, one scenario, one run log.
- Playwright MCP + Chrome Headless Shell is the default; do not silently
  switch engines mid-run.
- No suite redesign mid-run. If the scenario is impossible, abandon with reason.
- No drive-by exploration outside the goal unless the persona must orient
  briefly (record those clicks too).
- No code changes. No commits.
- Prefer fail-loud telemetry over silent guesses.

## References (read when needed)

- `references/playwright-mcp.md` — default driver, caps, token tips
- `references/scenario-format.md` — concrete scenario + **run-log schema**
- `references/personas.md` — persona traits to embody
- `references/proto-scenarios.md` — context if the assigned case maps to a proto
- `references/runtimes.md` — runtime pairing + install pointers
- `references/trackers.md` — not used by this skill (filing is `/ux-test-hard`)

## Autonomy

- Drive the browser for the assigned case only (via Playwright MCP).
- Write the run log + screenshots (+ optional video/trace paths).
- Stop when pass, stuck (after verify retries), or abandon criteria hit.

## Result

```text
Status: pass | stuck | abandon | blocked-questions
Findings: click count + short path; key defects observed
Actions: run log path; screenshot paths; optional video/trace
Verification: post-step checks performed; final UI state
Remaining blockers
Confidence
```
