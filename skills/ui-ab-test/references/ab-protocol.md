# A/B* protocol

Orchestrator procedure for `/ui-ab-test`. Personas, proto-scenarios, and
scenario/run-log shapes come from sibling skills **`/ux-test-hard`** and
**`/ux-test-lite`** (same install parent after `install-skills.sh`).

After install, load when needed:

- `../ux-test-hard/references/personas.md`
- `../ux-test-hard/references/proto-scenarios.md`
- `../ux-test-hard/references/scenario-format.md`
- `../ux-test-lite/SKILL.md` (execution playbook)

If a sibling path is missing, invoke the skill by name and ask the user to
install agent-foundry skills — do not invent a parallel persona catalog.

## Variants

Each variant needs a stable `id` and a reachable `url` (or instructions to
reach that URL: branch checkout, feature flag, build artifact).

```yaml
variants:
  A:
    label: "control"
    url: "http://127.0.0.1:3000"
  B:
    label: "treatment — new share sheet"
    url: "http://127.0.0.1:3001"
    flag: "share_sheet_v2=true"
```

≥2 variants required. More than two: still matched matrix; judge pairwise or
as control vs each treatment (state which in the report).

## Cohort presets

| Cohort | Personas (default) | Scenarios |
|--------|--------------------|-----------|
| `smoke` | 2–3 (e.g. first-time-non-technical, impatient-power-user, mobile-user) | 1–2 critical goals |
| `standard` | 5–6 (full base set from `/ux-test-hard` personas) | 3–5 covering CTA + click-depth + one state/responsive proto |
| `deep` | 10+ (base set + project overrides / duplicates with harder constraints) | Broad proto coverage + edge cases |

Override with `ui_ab_test.personas` / `scenarios` when the product surface is narrow.

## Matched matrix (anti-bias)

For every variant, run the **same** list of `persona × scenario × track` cells.

Rules:

1. Identical goals, expected outcomes, constraints, max clicks, abandon rules.
2. Identical step/time budgets (`budget` binding or defaults below).
3. **Fresh browser state** per cell: Playwright MCP `--isolated` (or clear
   cookies/storage). No shared session across variants. Same driver on every
   cell: `@playwright/mcp` + Chrome Headless Shell (`references/playwright-mcp.md`).
4. **Execution order** (`order`):
   - `alternate` (default): A,B,A,B… or round-robin across variants
   - `random`: shuffle cells with a recorded seed
   - `a-then-b`: only when debugging; note warmup bias risk in the report
5. Do not tune prompts mid-cohort to favor a variant.

### Budget defaults

```yaml
budget:
  max_clicks_per_case: 25
  max_minutes_per_case: 8
  max_parallel: 2
  max_total_minutes: 90   # smoke≈30, standard≈90, deep≈180 unless overridden
```

Stop with `budget-exhausted` if wall clock hits `max_total_minutes`; report
partial results and mark confidence lower.

## Artifacts under `run_root` (default `reports/ui_ab`)

```text
reports/ui_ab/
  matrix.md                 # persona × scenario × track plan
  manifest.yaml             # machine-readable dispatch list
  briefs/                   # one brief per cell (when no native spawn)
  runs/
    <variant_id>/
      <track>/
        <case_id>__<ts>.md  # run log (+ screenshots nearby)
  blind/
    mapping.yaml            # PRIVATE: X/Y → real variant ids (orchestrator only)
    bundle/                 # anonymized logs/screens for the judge
  summary.yaml              # final machine summary (unblinded)
```

## Manifest shape (`manifest.yaml`)

```yaml
ab_id: <slug>
hypothesis: <one line>
cohort: standard
order: alternate
seed: <optional>
variants:
  A: { url: "...", label: "control" }
  B: { url: "...", label: "treatment" }
tracks: [vision, dom]
cases:
  - case_id: share-node-contextual
    persona: impatient-power-user
    scenario_ref: ...
    viewport: desktop
    max_clicks: 25
cells:
  - case_id: share-node-contextual
    variant: A
    track: vision
    start_url: ...
    brief: briefs/share-node-contextual__A__vision.md
    status: pending
```

## Dispatch

**Native subagents:** spawn one worker per cell (or batched by variant) with
the brief as the prompt; point vision cells at `/ux-test-lite` playbook;
point DOM cells at the dom-code-walker brief in `dual-track-workers.md`.

**No spawn API:** write briefs under `briefs/`, run them yourself in
deterministic order, attach run-log paths back onto `manifest.yaml`.

## Blinding

Before judging:

1. Assign `Variant X` / `Variant Y` (or X/Y/Z…) randomly; write
   `blind/mapping.yaml` (orchestrator-only; do not show the judge).
2. Copy logs/screenshots into `blind/bundle/`, rewriting variant labels,
   URLs hostnames if they leak identity, and folder names.
3. Judge only the blind bundle + metrics tables with X/Y labels.
4. Unblind after the decision draft; put real names in the executive report.

If blinding is impossible (single URL with visible “NEW” chrome), state that
limitation and lower confidence.
