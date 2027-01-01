# Playwright MCP + Chrome Headless Shell (default)

**Default browser stack** for `/ux-test-lite`, `/ux-test-hard`, and `/ui-ab-test`:

- MCP server: **`@playwright/mcp`**
- Engine: **Chromium Headless Shell** (`chromium-headless-shell`) via
  `browserName: chromium` + headless (no system Chrome channel)

Assume it is installed and wired in the host MCP client. Setup lives in the
repo (not inside the installed skill tree):

- `scripts/install-playwright-mcp.sh` — install / `--check` / `--dry-run`
- `config/playwright-mcp/` — client snippets + `mcp.chromium-headless.json`

## Recommended server args

```bash
npx @playwright/mcp@latest \
  --headless \
  --isolated \
  --caps=vision,devtools,testing,storage
```

Or: `--config config/playwright-mcp/mcp.chromium-headless.json` (repo cwd).

| Setting | Purpose |
|---------|---------|
| `--headless` + Chromium (no `chrome` channel) | Chrome Headless Shell |
| `--isolated` | Fresh in-memory profile per session (clean UX / A/B* state) |
| `vision` | Screenshot/coordinate tools for vision-walker |
| `devtools` | Video + Playwright Traces for animation / friction debug |
| `testing` | Post-step visibility assertions |
| `storage` | Clear cookies/storage between cases |

Firefox / WebKit / system Chrome are **optional only** — do not default to them.

## Token efficiency & artifact quality

**DOM / E2E navigation (default path for both tracks when structuring the page):**

1. `browser_navigate` → confirm load.
2. Prefer **`browser_snapshot`** (accessibility / ARIA tree with `ref`s) and
   **`browser_find`** / scoped snapshots (`target`, `depth`) over full-page
   dumps on large UIs.
3. Act with `browser_click` / `browser_type` / … using snapshot **`ref`** or a
   role/name locator — not brittle CSS from the suite.
4. After every action: verify via the returned snapshot or
   `browser_verify_*` (testing cap). Record no-change → retry → stuck.

**Visual inspection:**

- Use **`browser_take_screenshot`** for hierarchy, occlusion, contrast,
  animation freeze-frames, and vision-walker evidence.
- Do **not** screenshot every micro-step — snapshots are cheaper tokens.
- Vision-walker (VLM) may additionally use `vision` coordinate clicks when
  refs are missing or canvas/custom widgets lack a11y nodes.

**Telemetry (always into the run log):**

- `browser_console_messages`
- `browser_network_requests` (filter to API / failed when noisy)
- Optional: `browser_start_video` / `browser_stop_video`,
  `browser_start_tracing` / `browser_stop_tracing` for janky motion or
  hard-to-repro friction (store paths under `run_logs_dir` / `run_root`).

**Clean state:**

- New isolated context per case, or clear storage/cookies (`storage` cap)
  before each persona×scenario (and each A/B* variant cell).

## If MCP is missing

Record `browser_tool: playwright-mcp (unavailable)` in the run log, tell the
user to run `./scripts/install-playwright-mcp.sh` and wire
`config/playwright-mcp/`, and stop — do not invent telemetry.
