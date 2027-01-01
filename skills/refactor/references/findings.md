# Findings

Load this before a borderline classification, or when choosing a scanner.

## dead

A definition nothing uses: function, method, class, constant, import,
parameter, file, private module.

Leave it `hold` when any of these are true:

- Re-exported from a package entry (`__init__`, `index`, public barrel).
- The name appears as a string: entry point, registry, decorator, route, CLI, config, test name.
- A framework convention owns it (`test_`, fixture, migration).
- The repo treats it as a published API.

A scanner hit is a lead. Confirm with a search for the symbol and for
`"symbol"`. A hit other than the definition itself means it is not a
low-risk delete.

## duplicate

The same behavior in two or more places. Action is `extract` or `dedupe`:
one copy, callers updated. Delete a copy only after the shared one exists.

Omit near-misses that differ in edge cases or units. Two copies of three
lines are usually not worth an item.

"Used in several places" is this kind. It is a reason to share, not to delete.

## simplify

A local rewrite with the same behavior: shrink a function, name a hidden
step, drop a branch that cannot run, call a helper the repo already has.

Out of scope: a new architecture, a new dependency, a performance project,
an API change, a formatting-only diff.

## artifact

Something that is not part of the running system: commented-out code,
scratch scripts, stale generated dumps, orphaned assets, debug leftovers.

Keep examples the docs point at, fixtures tests load, migrations, licenses,
and lockfiles.

## Scanners

Use one only when it is already installed. Do not add it. Search
(`rg -n`) is the default. Scanner output never overrides a real reference.

| Stack | When it is already available |
|-------|------------------------------|
| Python | `ruff check --select F401,F841` |
| JS/TS | project `knip`, or the repo's existing unused-import lint |
| Go | `go vet`, or staticcheck if the repo uses it |
| Rust | `cargo clippy -W dead_code` for the crate already in scope |

## Auto gate

`apply` during auto only when all are true:

- The delete is unreferenced, the artifact has no readers, or the duplicate is an exact private copy.
- No public export, string dispatch, or framework hook.
- `risk: low` and `confidence: high`.
- The touched area has a test or typecheck command, or the delete is a file with zero references.

Otherwise write `hold`.
