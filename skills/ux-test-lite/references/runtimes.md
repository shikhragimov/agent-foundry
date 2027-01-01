# Runtimes (portable pairing)

Skills describe *what* to plan, run, and critique. The **default browser
driver** for execution is fixed for consistency:

**Playwright MCP (`@playwright/mcp`) + Chrome Headless Shell**

See `references/playwright-mcp.md` and repo `config/playwright-mcp/` +
`scripts/install-playwright-mcp.sh`.

## Public foundry + private lab

- **`agent-foundry`** (this repo): portable skills + example `.agent/project.yaml`.
- **Project / lab repo** (often private): real `ux_test` / `ui_ab_test` bindings,
  meta-scenarios, personas overrides, app URL, tracker project slug.
- Install skills (`./scripts/install-skills.sh`) and Playwright MCP
  (`./scripts/install-playwright-mcp.sh`), wire MCP snippets from
  `config/playwright-mcp/`, then open the **lab repo** as the working tree.

## Skill split by model tier

| Skill | Model fit | Job |
|-------|-----------|-----|
| `/ux-test-hard` | Strong / frontier | Plan suite, critique logs, file tracker tasks |
| `/ux-test-lite` | Local VLMs / fast cloud (e.g. Qwen3-VL, Qwen 3.6 MoE, Fara-class, small cloud) | Execute one persona × one scenario via Playwright MCP |
| `/ui-ab-test` | Strong orchestrator | Matched A/B* across variants; dual-track dispatch; blind judge |

Do not overload `/ui-ux` — that skill stays static design/mockup review.

## Runtime notes

- **Cursor / Antigravity:** invoke slash skills explicitly; browser via
  Playwright MCP (snippets in `config/playwright-mcp/`). Skills install under
  `~/.cursor/skills`, `~/.gemini/config/skills`, and optionally `~/.agents/skills`.
- **Codex / `~/.agents/skills`:** same skill folders; MCP via `codex.mcp.toml`
  pattern. Keep `allow_implicit_invocation: false` unless the user changes policy.
- **Claude Code / generic MCP:** merge `claude-code.mcp.json` / `generic.mcp.json`.
- **Grok Bot / Cloud Agents:** same markdown skills; prefer Playwright MCP when
  attached, else note unavailability in the run log.
- **Hermes Agent + local models:** `/ux-test-lite` on a VLM for vision-heavy
  steps; `/ux-test-hard` on a stronger model for plan/critique. Share
  `reports/ux_runs` as the handoff artifact. Still target Playwright MCP +
  headless shell when the host can run Node.

## Browser tooling (default vs fallback)

1. **Default:** Playwright MCP + Chrome Headless Shell — a11y snapshots,
   targeted `find`, Chromium screenshots, console/network, optional video/traces
   (`references/playwright-mcp.md`).
2. **Optional only:** other MCP browsers or computer-use if Playwright MCP is
   impossible to attach — record the tool name and lower confidence; never
   switch engines mid-cohort for A/B*.

If a telemetry channel is unavailable, record `unavailable` — do not invent data.

## Install reminder

`scripts/install-skills.sh` copies each `skills/<name>/` tree (including
`references/`) as a unit. Relative paths like `references/personas.md` stay
valid after install. Meta folder `skills/_portable/` is not installed.
`config/playwright-mcp/` and `scripts/install-playwright-mcp.sh` stay in the
repo (not copied into IDE skill folders).
