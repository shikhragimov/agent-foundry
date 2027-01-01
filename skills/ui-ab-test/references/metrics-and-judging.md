# Metrics and blind judging

## Anti-bias checklist (before scoring)

- [ ] Matched persona × scenario × budget on every variant
- [ ] Fresh browser state per run
- [ ] Order recorded (`alternate` / `random`+seed / `a-then-b` with caveat)
- [ ] Judge sees only `Variant X` / `Variant Y` labels
- [ ] No ungrounded beauty / “polish” numeric scores
- [ ] Asterisk caveat present in the executive report

## Primary metrics (objective)

Aggregate **per variant** (and per track when useful). Prefer medians for
skewed click/time distributions; report n, median, mean.

| Metric | Definition |
|--------|------------|
| Task completion rate | `pass` / attempted cases (exclude infra failures from denominator or split them out) |
| Steps / clicks to goal | From run-log `click_count_to_goal` on passes; also report distribution |
| Backtracks / retries | Explicit back-nav, undo, re-open same control, post-step `no-change-retry` |
| Dead-click / error rate | Clicks with no UI change + validation/runtime errors during the flow |
| Console / network errors | Count of distinct error signatures in the run |
| A11y / DOM defect count | From dom track: missing name/role, focus trap, occluded control, etc. |
| Time-to-first-action | Seconds from load to first intentional user action |

Optional derived: **friction index** = normalized blend of (1 − completion) +
z-scored clicks + backtracks + errors — define weights in the summary file;
never hide raw metrics behind only the index.

## Secondary (qualitative — evidence required)

Persona-specific friction quotes **must** cite:

- screenshot path and/or
- DOM snippet / a11y node and/or
- click-path step number

Forbidden: “looks 8/10”, “more modern”, “prettier”, taste claims without a
task impact. Allowed: “primary CTA below fold on mobile — first-time persona
abandoned (shot `.../mobile.png`)”.

## Blind judging procedure

1. Build metric tables keyed by `Variant X` / `Variant Y` only.
2. List top defects per variant with evidence paths (still blind labels).
3. Draft decision using the rubric below **before** opening `blind/mapping.yaml`.
4. Unblind; rewrite labels for the executive report; keep the same decision
   unless a blinding leak is discovered (then mark `Inconclusive`).

## Decision rubric

| Decision | When |
|----------|------|
| **Ship B** | B wins primary metrics on the hypothesized flows with material delta; no new Critical defects; confidence ≥ medium |
| **Keep A** | A wins or B introduces Critical/Major regressions that outweigh gains |
| **Iterate / Hybrid** | Mixed: keep specific B wins (name them) and retain A patterns elsewhere; or fix listed B blockers then re-run smoke |
| **Inconclusive — needs human validation** | Tiny n, infra noise, blinding failure, ties within noise, or only subjective disagreement |

Always attach **confidence**: `low` | `medium` | `high` — driven by cohort
size, track coverage, blinding integrity, and infra failure rate — not vibes.

### Material delta (rule of thumb)

With `smoke`, treat results as directional only (confidence ≤ medium).
With `standard`/`deep`, prefer calling a winner when completion rate or
median clicks differ consistently across ≥2 personas on the hypothesis flow
**and** defect severity supports it. When unsure → `Inconclusive` or
`Iterate / Hybrid`.

## Tracker filing

After unblind, optional filing via `/ux-test-hard` tracker conventions
(`markdown` / `github` / `dead_simple_manager`). One issue per distinct
defect or hybrid follow-up — link run logs + screenshots. See sibling
`../ux-test-hard/references/trackers.md` when installed.
