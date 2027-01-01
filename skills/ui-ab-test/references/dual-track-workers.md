# Dual-track workers

Every matrix cell that includes a track runs **identically** on each variant.
Tracks are complementary — not optional duplicates of the same inspection.

**Shared driver (both tracks):** Playwright MCP (`@playwright/mcp`) +
**Chrome Headless Shell**. See `references/playwright-mcp.md` and
`../ux-test-lite/references/playwright-mcp.md` when installed beside this skill.

| Track | Codename | Typical model | Skill / playbook |
|-------|----------|---------------|------------------|
| Visual / screenshot | `vision-walker` | Pixel/VLM agents (Fara-class, UI-TARS, Mistral Nano, Qwen-VL, …) | `/ux-test-lite` + MCP `vision` / screenshots |
| DOM / frontend-code | `dom-code-walker` | Strong coding models | This brief + MCP a11y snapshots / testing (+ optional repo) |

Set `ui_ab_test.tracks`: `vision` | `dom` | `both` (default).

---

## 1. Vision-walker (`vision`)

**Job:** Behave like a user who primarily sees pixels. Catch hierarchy,
contrast, occlusion, hit-target issues, animation glitches, and confusion
that pure DOM inspection alone misses.

**Playbook:** Follow `/ux-test-lite` on Playwright MCP. Enable MCP capability
`vision` (and `devtools` when recording video/traces). Still use a11y
snapshots for cheap orientation when refs exist; lean on
`browser_take_screenshot` + coordinate tools when widgets lack accessible
names (canvas, icon-only chrome, custom hit regions).

**Emphasize in the brief:**

- Clean isolated context per cell; same viewport budget as the DOM twin.
- Record click path + count; screenshot desktop/mobile as required.
- Flag: hidden/overlapped controls, weak hierarchy, janky motion, missing
  feedback after click, unreachable mobile targets.
- Optional: short video / trace around suspect animations.
- Do **not** deep-dive frontend source on this track (leave that to `dom`).

**Brief template** (`briefs/<case>__<variant>__vision.md`):

```markdown
# Vision-walker brief
Skill: /ux-test-lite
Driver: playwright-mcp + chrome-headless-shell
Track: vision
MCP_caps: vision,devtools,testing,storage
Variant_id: <A|B|…>   # omit real marketing names; use id only
Persona: <id>
Scenario: <goal / expected_outcome / constraints>
Start_url: <url>
Viewport: desktop|mobile|both
Budget: max_clicks=<n>; max_minutes=<n>
Clean_state: required (isolated profile / cleared storage)
Output_run_log: <path under run_root/runs/...>
Rules: post-step verify; prefer snapshots then screenshots; no source dive;
       no critique of other variants
```

---

## 2. DOM / code-walker (`dom`)

**Job:** Inspect structure and link friction to root causes. Use Playwright
MCP accessibility snapshots (`browser_snapshot` / `browser_find`), testing
assertions, console/network, routing/state depth, and — when `repo_path` is
set — frontend source for concrete fix pointers.

**Still one persona × one scenario.** Complete (or abandon) the same goal;
instrument along the way. Prefer **refs + scoped snapshots** for token
efficiency; screenshots only when visual evidence is needed for a defect.

**Inspect checklist:**

- Landmarks, headings, control roles/names; duplicate or missing labels
- `aria-*`, focus order, keyboard traps, offscreen focusables
- Console errors/warnings; failed network calls during the flow
- Click depth vs information architecture (e.g. share only under parent tree)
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
Driver: playwright-mcp + chrome-headless-shell
Track: dom
MCP_caps: testing,storage,devtools
Variant_id: <A|B|…>
Persona: <id>
Scenario: <goal / expected_outcome / constraints>
Start_url: <url>
Viewport: desktop|mobile|both
Budget: max_clicks=<n>; max_minutes=<n>
Clean_state: required
Repo_path: <path or none>
Output_run_log: <path>
Rules: same goal as vision track; a11y snapshots first; evidence-backed code
       pointers only; no cross-variant comparison in the worker; no commits
```

---

## Orchestrator duties across tracks

- Same case ids and budgets on vision and dom for fair aggregation.
- Same Playwright MCP + headless shell on every cell — do not mix engines
  inside one A/B* cohort.
- If MCP is unavailable, stop and point at
  `./scripts/install-playwright-mcp.sh` + `config/playwright-mcp/` — do not
  fabricate a track.
- Workers never see the other variant’s results or the hypothesis “winner”.
