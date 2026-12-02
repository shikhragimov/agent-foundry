---
name: anti-slop
description: >-
  Scans code and project docs for generated filler and low-quality padding;
  proposes what to delete or rewrite. Also hunts stale generated docs/data,
  verbose prose, fawning, and unprofessional junk that should not be committed.
  Use when the user invokes /anti-slop or asks to remove generated junk,
  bloat, or non-human code smell before review or merge. Do not use for
  security issues (use /security-reviewer) or requirement/architecture
  alignment (use /auditor).
disable-model-invocation: true
---
# Anti-Slop

Invoke: **`/anti-slop`**

Hunt generated filler and project junk that should not survive in serious
code. **Report-first** — propose deletes/rewrites; do not mass-edit unless the
user asks after the report.

Volume is not quality. A marketing README plus a giant dump is not a project.

Agents over-produce. Cut generated docs and data that nobody asked for
and that will rot; local one-offs that should not be committed; lectures
where a short sentence would do. Prefer **delete**. Be laconic. Do not
commit unless asked.

Hand off: security issues → `/security-reviewer`; requirement or architecture
alignment → `/auditor`.

---

## Bindings

Read **only** `.agent/project.yaml` → `anti_slop`.

| Key | Meaning | Fallback |
|-----|---------|----------|
| `scope` | Paths/globs | chat → recent diff / focused dirs — not the whole monorepo unless asked |
| `output` | Report path | `reports/anti_slop.md` |

---

## Workflow

1. Resolve scope (chat → binding → recent diff / new files → ask if huge).
2. Sample code, tests, configs, docs, comments, dumps the agent just added.
   Cite path + short snippet. If a careful human would not commit it →
   **Remove**. If it only restates code or the previous sentence → Remove
   or Rewrite shorter.
3. Read `references/catalog.md` and score against that catalog. Skip taste
   nits a careful human might write.
4. Each finding: **Remove** / **Rewrite** / **Keep** (reason).
5. Order: should-not-commit > stale generated docs/data > verbosity >
   fawning > theater.
6. Write `output` + a delete/rewrite checklist by impact.
7. Clean up only if asked. No drive-by refactors.

---

## Report format

```markdown
# Anti-slop report

## Scope
## Verdict
one paragraph: don't-commit / stale docs / verbosity — what to delete first

## Findings
### [Remove|Rewrite|Keep] path — short title
- Evidence:
- Why it reads as generated filler:
- Suggested action:

## Delete / rewrite checklist
ordered by impact

## Left alone on purpose
optional
```

---

## Result

```text
Status: reported | cleaned
Findings: Remove / Rewrite / Keep counts; top deletes
Actions: report path; files changed if cleaned
Verification: scope covered
Remaining blockers
Confidence
```

---

## Autonomy

- Write the report. Edit the tree only if asked.
- Never treat lines-of-code, file count, or “completeness” as quality.
