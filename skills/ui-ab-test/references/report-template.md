# Report templates

Write both artifacts unless the user asks for one only.

## Executive Markdown (`report_output`)

```markdown
# UI A/B* report — <ab_id>

## Asterisk
Agent A/B* measures objective UX friction under synthetic personas. It does
**not** claim statistical equivalence to production users or subjective taste.

## Hypothesis
## Variants (unblinded)
| Id | Label | Target |
|----|-------|--------|

## Cohort & method
- cohort: smoke|standard|deep
- personas / scenarios / tracks
- order + seed
- budget
- blinding: ok | leaked | skipped (reason)

## Decision
**Ship B | Keep A | Iterate / Hybrid | Inconclusive — needs human validation**
- Confidence: low|medium|high
- One-paragraph rationale (metrics + defects, no taste scores)

## Primary metrics
| Metric | Variant A | Variant B | Delta |
|--------|-----------|-----------|-------|

## Defects (severity-ordered)
### Variant A
### Variant B

## Qualitative friction (evidence-backed)
- persona — quote — evidence path

## Hybrid / follow-ups (if any)
## Tracker
ids or paths filed
## Limits & next human checks
```

## Machine summary (`summary_output`)

YAML default (JSON acceptable if the runtime prefers):

```yaml
ab_id: <slug>
asterisk: synthetic-agent-ab
hypothesis: <string>
decision: ship_b | keep_a | iterate_hybrid | inconclusive
confidence: low | medium | high
cohort: smoke | standard | deep
order: alternate | random | a-then-b
seed: <null|string>
blinding: ok | leaked | skipped
variants:
  A: { label: control, url: "..." }
  B: { label: treatment, url: "..." }
tracks: [vision, dom]
metrics:
  A:
    n_attempted: 0
    n_pass: 0
    completion_rate: 0.0
    clicks_to_goal_median: null
    clicks_to_goal_mean: null
    backtracks_mean: null
    dead_click_rate: null
    console_network_errors: 0
    a11y_dom_defects: 0
    time_to_first_action_median_s: null
  B: { ... }
defects:
  - variant: A
    severity: major
    title: <string>
    evidence: [<paths>]
qualitative:
  - persona: <id>
    variant: B
    note: <string>
    evidence: [<paths>]
artifacts:
  matrix: reports/ui_ab/matrix.md
  manifest: reports/ui_ab/manifest.yaml
  report: reports/ui_ab_report.md
tracker: []
```

## Matrix snippet (`run_root/matrix.md`)

```markdown
# A/B* matrix — <ab_id>
| case_id | persona | scenario | viewport | tracks | protos |
|---------|---------|----------|----------|--------|--------|
```
