# Playwright MCP + Chrome Headless Shell

Default browser stack for agent-foundry UX skills:

- `/ux-test-lite` — execution
- `/ux-test-hard` — plan / critique
- `/ui-ab-test` — synthetic A/B* (vision + DOM tracks)

**Stack:** [`@playwright/mcp`](https://www.npmjs.com/package/@playwright/mcp) + **Chromium Headless Shell** (`chromium-headless-shell`).

Other engines (Firefox / WebKit / system Chrome) are optional escape hatches only — never the project default.

## Install

```bash
./scripts/install-playwright-mcp.sh
./scripts/install-playwright-mcp.sh --check
./scripts/install-playwright-mcp.sh --dry-run
./scripts/install-playwright-mcp.sh --with-deps   # OS libraries when needed
```

Requires **Node.js ≥ 18** and `npx`.

## Default launch flags

```bash
npx @playwright/mcp@latest \
  --headless \
  --isolated \
  --caps=vision,devtools,testing,storage
```

Or pass the shared config (from repo root):

```bash
npx @playwright/mcp@latest --config config/playwright-mcp/mcp.chromium-headless.json
```

| Flag / setting | Why |
|----------------|-----|
| `browserName: chromium` + `headless: true` (no Chrome channel) | Uses bundled **chromium-headless-shell**, not full GUI Chromium |
| `--isolated` | Fresh in-memory profile — required for clean UX / A/B* sessions |
| `vision` | Coordinate clicks for screenshot/VLM vision-walker tracks |
| `devtools` | Video + Playwright Traces for animation / friction debug |
| `testing` | Visibility assertions for post-step verification |
| `storage` | Clear / seed cookies & storage between runs |

## Client snippets

| Client | File |
|--------|------|
| Cursor | `cursor.mcp.json` → merge into Cursor MCP settings |
| Claude Code | `claude-code.mcp.json` → project `.mcp.json` or user MCP config |
| Codex | `codex.mcp.toml` → Codex MCP servers TOML |
| Antigravity / Gemini | `antigravity.mcp.json` |
| Generic MCP | `generic.mcp.json` |

After editing, **reload** the IDE / MCP client.

### Absolute config path tip

Snippets that use `--config config/playwright-mcp/...` assume the process cwd is the repo root. For global IDE configs, either:

1. Switch to CLI flags (`--headless --isolated --caps=...`), or
2. Pass an absolute `--config /path/to/agent-foundry/config/playwright-mcp/mcp.chromium-headless.json`.

## Docker / CI isolation (optional)

Run the MCP as an HTTP server inside a container with the headless shell, then point the client at the URL:

```bash
# inside container / CI job
npx @playwright/mcp@latest \
  --headless --isolated \
  --caps=vision,devtools,testing,storage \
  --host 0.0.0.0 --port 8931
```

```json
{
  "mcpServers": {
    "playwright": {
      "url": "http://127.0.0.1:8931/mcp"
    }
  }
}
```

Use `--no-sandbox` only when the container runtime requires it.

## Token-efficient agent usage

1. **Navigate with accessibility snapshots**, not screenshots: `browser_snapshot`, `browser_find`, then click/type by `ref`.
2. Prefer **scoped** snapshots (`target`, `depth`) and `browser_find` on large pages.
3. Take **`browser_take_screenshot`** for visual/hierarchy defects and vision-walker evidence — not every step.
4. Collect **`browser_console_messages`** + **`browser_network_requests`** into the UX run log.
5. Enable **video / traces** (`devtools`) when debugging animation jank or flaky flows; keep them off for cheap smoke runs if token/disk budget is tight.
6. One clean browser context per case (`--isolated` or storage clear) — especially for A/B*.

Skills document the same playbook under each skill’s `references/playwright-mcp.md`.
