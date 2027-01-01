---
name: refactor
description: >-
  Finds unused and dead code, logic copied in several places, behavior-preserving
  refactors, and leftover code artifacts. Writes an editable registry, then
  deletes or rewrites only approved items. Use when the user invokes /refactor
  or asks to check unused code, find what can be reused, see what to refactor,
  or remove unnecessary code artifacts. auto applies safe items; guided writes
  the registry and waits for edits. force is an alias of auto.
disable-model-invocation: true
---

# Refactor

Invoke: **`/refactor`**

Behavior-preserving cleanup. Every change is one item in a registry. The
registry is the plan. Code changes happen only by applying it.

Kinds: **dead** (unused), **duplicate** (same behavior in several places — share
it), **simplify** (smaller shape, same behavior), **artifact** (leftover files
and commented-out code).

## Modes

**guided** (default) — write the registry and stop. The user edits `decision`.
Apply only after they say to apply.

**auto** — write the same registry, then apply items that pass the auto gate.
Leave the rest as `hold`. **force** means auto.

Resolve mode in this order:

1. Words in this turn. Check / look / propose / "I'll edit" → guided, even if
   the binding says auto. auto / force / "do it" / "clean it" / "delete the
   unused code" → auto.
2. Else `.agent/project.yaml` → `refactor.mode`.
3. Else **guided**.

## Bindings

Read **only** `.agent/project.yaml` → `refactor`.

| Key | Meaning | Fallback |
|-----|---------|----------|
| `mode` | `auto` or `guided` | `guided` |
| `scope` | Paths | Chat scope. If the repo is large and scope is unclear, ask once |
| `output` | Registry path | `reports/refactor-registry.yaml` |
| `verify` | Command after applied items | The repo's usual test command, if it is obvious. Otherwise say verification was static only |

## Checklist

```
- [ ] Mode and scope
- [ ] Scan: dead, duplicate, simplify, artifact
- [ ] Write registry and validate it
- [ ] guided: stop
- [ ] auto, or the user said apply: re-read, validate, apply, verify
- [ ] Write results back into the registry
```

## Scan

Stay inside the scope. One item is one change.

Every item needs evidence: path, symbol when there is one, and why (search or
tool output). No evidence → do not emit the item.

Read [references/findings.md](references/findings.md) before a borderline call
(dynamic use, public API, generated code, "used in many places") and before
picking a scanner. Use a dead-code tool only when the repo already has it. Do
not add dependencies.

## Registry

Match [references/registry.md](references/registry.md). `id` is the first key
of each item. List order is apply order.

Initial `decision`:

- sure and local → `apply`
- uncertain, public, or a design choice → `hold`
- noise worth showing → `skip`

Set `base` to the current git HEAD, or `none` if this is not a git checkout.

Validate from the directory that contains this `SKILL.md`:

```bash
python3 scripts/validate_registry.py <output>
```

Fix the file until the validator exits 0. Do not apply an invalid registry.

## Guided stop

Stop after a valid registry. Do not edit code in that turn.

Tell the user the path, counts by kind and by decision, and that `decision`
may be `apply`, `skip`, or `hold`. They say **apply** when ready.

## Apply

When mode is auto, or the user says apply:

1. Re-read the registry from disk. Edits win. Do not turn `skip` or `hold` back into `apply`.
2. If `base` is a commit and HEAD has moved, stop and say the registry is stale.
3. Validate again. Auto additionally runs `--gate auto` (rejects `apply` unless `risk: low` and `confidence: high`).
4. Set `status: applying`. Apply `decision: apply` items in list order. Share or extract before deleting the copies that call the new code. Leave every other file alone.
5. Run the item `verify` command, else the binding `verify`. On failure, undo that item, set `result: failed` and `decision: hold`, put the failure in `note`, and skip later items that touch the same files.
6. Set `result` on the remaining items (`applied`, `skipped`, or `held`). Set `status` to `applied`, or `blocked` if something failed and nothing was applied.
7. Do not commit.

Auto gate: apply only when the change preserves behavior, evidence shows the delete is unreferenced (or the duplicate is a private copy), and risk is low with high confidence. Public exports, string dispatch, decorators, routes, CLI entry points, and framework hooks stay `hold`.

## Guardrails

- Observable behavior stays the same.
- No commit, push, or new dependencies.
- No edits outside registry items.
- A delete needs a reference check. Search the symbol and its string form.
- Duplication is a share, not a delete.
- Comments and docs that explain live code stay.

## Result

```text
Status: proposed | applied | partial | blocked
Findings: counts by kind and decision
Actions: registry path; files changed if applied
Verification
Remaining blockers
Confidence
```
