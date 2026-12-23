# Dual-track workers

Every matrix cell that includes a track runs **identically** on each variant.
Tracks are complementary — not optional duplicates of the same inspection.

| Track | Codename | Typical model | Skill / playbook |
|-------|----------|---------------|------------------|
| Visual / screenshot | `vision-walker` | Pixel/VLM agents (Fara-class, UI-TARS, Mistral Nano, Qwen-VL, …) | `/ux-test-lite` |
| DOM / frontend-code | `dom-code-walker` | Strong coding models | This brief (+ optional repo read) |

Set `ui_ab_test.tracks`: `vision` | `dom` | `both` (default).

---

## 1. Vision-walker (`vision`)

**Job:** Behave like a user who only sees pixels. Catch hierarchy, contrast,
occlusion, hit-target issues, animation glitches, and confusion that DOM
inspection alone misses.

**Playbook:** Follow `/ux-test-lite` strictly (one persona × one concrete
scenario, mandatory post-step UI verification, structured run log).

**Emphasize in the brief:**

- Navigate from screenshots; prefer visible labels over guessed selectors.
- Record click path + count; screenshot desktop/mobile as required.
- Flag: hidden/overlapped controls, weak hierarchy, janky motion, missing
  feedback after click, unreachable mobile targets.
- Do **not** open DevTools or read source on this track.

**Brief template** (`briefs/<case>__<variant>__vision.md`):

```markdown
# Vision-walker brief
Skill: /ux-test-lite
Track: vision
Variant_id: <A|B|…>   # omit real marketing names; use id only
Persona: <id>
Scenario: <goal / expected_outcome / constraints>
Start_url: <url>
Viewport: desktop|mobile|both
Budget: max_clicks=<n>; max_minutes=<n>
Clean_state: required (fresh profile/storage)
Output_run_log: <path under run_root/runs/...>
Rules: post-step verify; no source/DOM inspection; no critique of other variants
```

---

## 2. DOM / code-walker (`dom`)

**Job:** Inspect structure and link friction to root causes. Use live DOM,
accessibility tree, console/network, routing/state depth, and — when
`repo_path` is set — frontend source for concrete fix pointers.

**Still one persona × one scenario.** Complete (or abandon) the same goal;
instrument along the way.

**Inspect checklist:**

- DOM landmarks, headings, control roles/names; duplicate or missing labels
- `aria-*`, focus order, keyboard traps, offscreen focusables
- Console errors/warnings; failed network calls during the flow
- Click depth vs DOM hierarchy (e.g. share action only under parent collection)
- Z-index / pointer-events / `disabled` / `aria-hidden` that block interaction
- When repo available: component/file guesses with path + symbol — not essays

**Run log extras** (append to the `/ux-test-lite` schema):

```markdown
## Track: dom
### A11y tree notes
### Console / network
### DOM friction → code (if repo_path)
- finding:
  evidence_dom:
  suspected_file:
  suggested_fix:
```

**Brief template** (`briefs/<case>__<variant>__dom.md`):

```markdown
# DOM-code-walker brief
Track: dom
Variant_id: <A|B|…>
Persona: <id>
Scenario: <goal / expected_outcome / constraints>
Start_url: <url>
Viewport: desktop|mobile|both
Budget: max_clicks=<n>; max_minutes=<n>
Clean_state: required
Repo_path: <path or none>
Output_run_log: <path>
Rules: same goal as vision track; evidence-backed code pointers only;
       no cross-variant comparison in the worker; no commits
```

---

## Orchestrator duties across tracks

- Same case ids and budgets on vision and dom for fair aggregation.
- If only one track can run (no VLM / no DOM tools), say so, run the other,
  and mark confidence lower — do not fabricate the missing track.
- Workers never see the other variant’s results or the hypothesis “winner”.
