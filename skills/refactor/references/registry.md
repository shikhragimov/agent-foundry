# Registry

Default path: `reports/refactor-registry.yaml`. Guided mode expects the user to
edit this file. Re-read it from disk before apply. List order is apply order.

```yaml
status: proposed          # proposed | applying | applied | blocked
mode: guided              # auto | guided
scope: src/app
base: abc1234             # git HEAD at scan time, or none
items:
  - id: R001
    kind: dead            # dead | duplicate | simplify | artifact
    action: delete        # delete | extract | dedupe | rewrite
    decision: apply       # apply | skip | hold
    risk: low             # low | medium | high
    confidence: high      # high | medium | low
    evidence:
      - path: src/app/util.py
        symbol: unused_helper
        lines: "40-58"
        note: the name and the string "unused_helper" appear only here
    change: Delete unused_helper.
    verify: pytest tests/test_util.py
    # result: applied      # applied | skipped | held | failed
    # note: failure or a short user note
```

A duplicate item looks like this:

```yaml
  - id: R002
    kind: duplicate
    action: extract
    decision: hold
    risk: medium
    confidence: medium
    evidence:
      - path: src/app/a.py
        symbol: parse_id
        lines: "10-28"
        note: same checks as normalize_id in src/app/b.py:40-61
      - path: src/app/b.py
        symbol: normalize_id
        lines: "40-61"
        note: second copy
    change: Keep one helper and call it from both sites.
```

Rules:

- One item, one change.
- `id` is the first key on each item. Evidence entries start with `path`.
- `evidence` has at least one entry, and each entry has `path` and `note`.
- Two-space indent, no tabs. Quote a value that would otherwise be read as a
  nested block. Keys are plain identifiers.
- Unknown keys are rejected, so a typo fails validation.
- The field the user edits is `decision`. They may also edit `change`.

Validate from the skill directory (the folder that contains `SKILL.md`):

```bash
python3 scripts/validate_registry.py reports/refactor-registry.yaml
python3 scripts/validate_registry.py reports/refactor-registry.yaml --gate auto
```

`--gate auto` fails when any `apply` item is missing `risk: low` or
`confidence: high`.

A `.json` file with the same keys is valid too.
