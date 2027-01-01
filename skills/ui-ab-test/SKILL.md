---
name: ui-ab-test
description: >-
  Orchestrates synthetic multi-persona A/B* comparisons between UI/UX variants
  (URLs, branches, feature flags, before/after builds). Builds a matched
  persona×scenario matrix, dispatches dual-track runners (vision/screenshot
  walkers + DOM/code walkers) on every variant, collects telemetry, and runs a
  blind comparative critique with Ship/Keep/Iterate/Inconclusive rubric. Use
  when the user invokes /ui-ab-test or asks for agent A/B UI comparison. Do not
  use for single-variant UX runs (/ux-test-hard + /ux-test-lite) or static
  design review (/ui-ux). Never claim statistical equivalence to human traffic.
disable-model-invocation: true
---

# UI A/B Test*

Invoke: **`/ui-ab-test`**

Hand off: single-variant suite plan/critique → `/ux-test-hard`; one browser
scenario run → `/ux-test-lite`; static design/mockup → `/ui-ux`.

**Synthetic A/B test with an asterisk.** Strong orchestrator models
(Gemini / Claude / GPT / Codex / Grok class) compare two or more UI variants
across matched synthetic cohorts. Excellent for **pre-release** friction,
task completion, and visual/DOM defect comparison. **Not** a substitute for
real human traffic, conversion stats, or ungrounded aesthetic preference scores.

**Default browser stack (both tracks):** Playwright MCP (`@playwright/mcp`) +
**Chrome Headless Shell**. See `references/playwright-mcp.md`.

## Asterisk (say this once per report)

> Agent A/B* measures objective UX friction under synthetic personas. It does
> **not** claim statistical equivalence to production users or subjective taste.

## Bindings

Read **only** `.agent/project.yaml` → `ui_ab_test`.

| Key | Meaning | Fallback |
|-----|---------|----------|
| `variants` | Map of id → target (`url`, optional `label`, `flag`, `branch`, `notes`) | chat → ask once |
| `hypothesis` | What changed / what you expect | chat |
| `cohort` | `smoke` / `standard` / `deep` | `standard` |
| `personas` | Explicit persona ids | cohort preset (see `references/ab-protocol.md`) |
| `scenarios` | Meta-scenario paths or inline ids | `ux_test.meta_scenarios` / `docs/ux_meta_scenarios.md` if present; else proto defaults via `/ux-test-hard` |
| `budget` | Max parallel runs, max minutes, max clicks/case | protocol defaults |
| `order` | `alternate` / `random` / `a-then-b` | `alternate` |
| `tracks` | `vision` / `dom` / `both` | `both` |
| `browser` | Driver id | `playwright_mcp` (Chrome Headless Shell) |
| `playwright_mcp_config` | MCP config path | `config/playwright-mcp/mcp.chromium-headless.json` if present |
| `run_root` | Root for manifests, logs, blinds | `reports/ui_ab` |
| `report_output` | Executive Markdown report | `reports/ui_ab_report.md` |
| `summary_output` | Machine-readable summary | `reports/ui_ab_summary.yaml` |
| `tracker` | Optional filing backend | inherit pattern from `/ux-test-hard` (`markdown` default) |
| `tracker_project` | DSM slug / GitHub `owner/repo` | ask if filing |
| `repo_path` | Frontend source root for DOM/code track | cwd if clearly a web app; else omit |

Do not load unrelated YAML sections. When expanding the matrix, you may read
sibling skill references **by skill name** after install (same parent skills
dir): `/ux-test-hard` and `/ux-test-lite` — see `references/ab-protocol.md`.

## Architecture

```text
Orchestrator (/ui-ab-test + /ux-test-hard planning/critique)
    │
    ├─ matched persona × scenario matrix (identical on every variant)
    │   Driver: Playwright MCP + Chrome Headless Shell (all cells)
    │
    ├─ Track A: vision-walker  → /ux-test-lite on VLM agents
    │            (screenshots + vision caps; Fara / UI-TARS / …)
    │
    └─ Track B: dom-code-walker → strong coding models
                 (a11y snapshots, console/network, optional source)
         │
         ▼
    Blind judge (labels → Variant X / Variant Y) → decision rubric
```

Details: `references/dual-track-workers.md`.

## Workflow

1. **Resolve targets** — ≥2 variants (URL / branch / flag / build). Restate
   hypothesis in one sentence. Ask once if a target or cohort is missing.
2. **Build matrix** — Use `/ux-test-hard` plan conventions (personas,
   proto-scenarios, scenario format). Same persona×scenario list for every
   variant. Cohort sizing: `smoke` 2–3 personas, `standard` 5–6, `deep` 10+.
   Write matrix + runner manifest under `run_root` (see protocol).
3. **Dispatch runners** — Prefer native subagent spawn when the runtime
   supports it. Otherwise write **ready-to-run dispatch briefs** (one brief
   per case×variant×track) and execute sequentially/batches yourself.
   Enforce: Playwright MCP + headless shell on every cell, fresh isolated
   browser state per run, matched budgets, `order` policy (alternate or
   randomize A/B to reduce warmup/cache bias).
4. **Collect telemetry** — Structured run logs compatible with
   `/ux-test-lite` schema; dual-track extras in
   `references/dual-track-workers.md`.
5. **Blind** — Copy/aggregate logs+screenshots with labels rewritten to
   `Variant X` / `Variant Y` (store mapping privately under `run_root/blind/`).
   Judge must not see which is “new”.
6. **Judge** — Compute primary metrics + evidence-backed qualitative notes
   per `references/metrics-and-judging.md`. Apply rubric:
   `Ship B` | `Keep A` | `Iterate / Hybrid` | `Inconclusive — needs human validation`.
7. **Unblind + report** — Write `report_output` + `summary_output` using
   `references/report-template.md`. Reveal mapping only in the final report
   after the decision rationale.
8. **Optional track** — File actionable issues via `/ux-test-hard` tracker
   conventions (Markdown / GitHub / Dead Simple Manager). No commits. No
   drive-by UI rewrites unless asked after the report.

## Autonomy

- Orchestrate matrix, manifests, dispatch, blind critique, reports.
- Spawn/dispatch subagents when available; otherwise produce executable briefs.
- Do not invent metrics or beauty scores without screenshot/DOM evidence.
- Do not claim human A/B statistical significance.

## References (read when needed)

- `references/ab-protocol.md` — matrix, cohorts, order, manifests, blinding
- `references/dual-track-workers.md` — vision-walker vs dom-code-walker briefs
- `references/metrics-and-judging.md` — metrics, rubric, anti-bias rules
- `references/report-template.md` — Markdown report + YAML/JSON summary shapes
- `references/playwright-mcp.md` — default Playwright MCP + headless shell

Sibling skills (installed beside this skill): `/ux-test-hard`, `/ux-test-lite`.

## Result

```text
Status: compared | inconclusive | blocked-questions | budget-exhausted
Findings: decision + confidence; top metric deltas; top defects per variant
Actions: report + summary paths; manifest/run dirs; tracker ids if filed
Verification: matched cohort, blind judge, clean sessions
Remaining blockers
Confidence
```
