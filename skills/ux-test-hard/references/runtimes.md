# Runtimes (portable pairing)

These skills are **runtime-agnostic**. They describe *what* to plan, run, and
critique — not a locked browser vendor API.

## Public foundry + private lab

- **`agent-foundry`** (this repo): portable skills + example `.agent/project.yaml`.
- **Project / lab repo** (often private): real `ux_test` bindings, meta-scenarios,
  personas overrides, app URL, tracker project slug.
- Install skills into the IDE/runtime discovery path (`./scripts/install-skills.sh`),
  then open the **lab repo** as the working tree so bindings resolve locally.

## Skill split by model tier

| Skill | Model fit | Job |
|-------|-----------|-----|
| `/ux-test-hard` | Strong / frontier | Plan suite, critique logs, file tracker tasks |
| `/ux-test-lite` | Local VLMs / fast cloud (e.g. Qwen3-VL, Qwen 3.6 MoE, Fara-class, small cloud) | Execute one persona × one scenario |
| `/ui-ab-test` | Strong orchestrator | Matched A/B* across variants; dual-track dispatch; blind judge |

Do not overload `/ui-ux` — that skill stays static design/mockup review.

## Runtime notes (non-lock-in)

- **Cursor / Antigravity:** invoke slash skills explicitly; use whatever browser
  or computer-use tools the session exposes. Skills install as copies under
  `~/.cursor/skills`, `~/.gemini/config/skills`, and optionally `~/.agents/skills`.
- **Codex / `~/.agents/skills`:** same skill folders; keep
  `allow_implicit_invocation: false` unless the user changes policy.
- **Grok Bot / Cloud Agents:** same markdown skills; browser via the runtime’s
  computer-use or Playwright-style tools when present.
- **Hermes Agent + local models:** prefer `/ux-test-lite` for execution with
  narrow steps; run `/ux-test-hard` on a stronger model (same machine or remote)
  for plan/critique. Share `reports/ux_runs` as the handoff artifact.

## Browser tooling

The lite skill must adapt to available tools: official browser MCP, computer
use, Playwright, CDP, etc. Capture screenshots and console/network by the
best available means; if a channel is unavailable, record `unavailable` in the
run log instead of inventing data.

## Install reminder

`scripts/install-skills.sh` copies each `skills/<name>/` tree (including
`references/`) as a unit. Relative paths like `references/personas.md` stay
valid after install. Meta folder `skills/_portable/` is not installed.
