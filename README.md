# agent-foundry

Portable agent skills + example project bindings (Cursor + Antigravity), plus a thin **agent-config MCP** that serves instruction markdown over Streamable HTTP.

```text
.agent/project.yaml          # example — copy into your repo as needed
skills/                      # source of truth (role skills, etc.)
skills/_portable/BINDING.md
scripts/install-skills.sh    # install into IDE discovery paths
scripts/install-playwright-mcp.sh  # UX browser stack (@playwright/mcp + headless shell)
config/playwright-mcp/       # MCP client snippets for UX skills
agent_config_mcp/            # Streamable HTTP MCP (get_bundle + resources)
rules/                       # local served markdown + catalog.json (uri → path; gitignored)
stash/                       # upstream refresh hints (gitignored)
config/agents/               # optional per-agent overlays
```

## Skills install

```bash
./scripts/install-skills.sh
```

Targets:

- `~/.cursor/skills/<name>` — Cursor
- `~/.gemini/config/skills/<name>` — Antigravity / Gemini (all workspaces)
- `~/.agents/skills/<name>` — shared agents path (some runtimes)
- `~/.codex/skills/<name>` — Codex user skills (`$CODEX_HOME/skills`)

Never touches `~/.cursor/skills-cursor` or Codex `~/.codex/skills/.system`. After install, reload the IDE.

Cursor also discovers `~/.agents/skills`, so the default install may list a
skill twice in Cursor. Pass `--no-agents` to skip that target, or
`--agents-only` / `--codex-only` / `--cursor-only` / `--gemini-only` to install just one.

Options: `--dry-run`, `--cursor-only`, `--gemini-only`, `--agents-only`, `--codex-only`, `--no-agents`, `--no-codex`.  
Legacy alias: `./scripts/link-to-cursor.sh`.

## Playwright MCP (UX browser skills)

Default driver for `/ux-test-lite`, `/ux-test-hard`, and `/ui-ab-test`:

```bash
./scripts/install-playwright-mcp.sh
./scripts/install-playwright-mcp.sh --check
```

Wire the IDE MCP client with snippets under `config/playwright-mcp/`
(Cursor, Codex, Claude Code, Antigravity, generic), then reload.

## Agent config MCP

Thin read-only Streamable HTTP MCP: serves instruction markdown. URI map is local `rules/catalog.json` (not in git).

```bash
uv sync
uv run agent-config-mcp --port 8090
# listens 0.0.0.0 when free; if Tailscale serve owns :8090, binds 127.0.0.1 + LAN IP
# http://127.0.0.1:8090/mcp  ·  http://<lan>:8090/mcp  ·  Tailscale via serve → localhost
```

Session start: `get_bundle(project="<folder>")` once. Optional `agent=<id>` adds `config/agents/<id>.md`.

`get_bundle` defaults to **all** shared rules in **`mode=full`** (complete markdown). That is the large-model / long-context path.

| Goal | Call |
|------|------|
| All rules, full text (default) | `get_bundle(project="<folder>")` or `get_bundle(project="<folder>", mode="full")` |
| One rule | `get_bundle(rule="lab-services")` — slug, filename, title, or `agent-config://shared/...` URI |
| Skills handbook | `get_bundle(rule="skills-registry")` — serves foundry-root `skills_registry.md` |
| Small / local models | `get_bundle(project="<folder>", mode="compact")` — rule names + one-liners, skill names + one-liners |

Host default for compact: set env `AGENT_CONFIG_DEFAULT_MODE=compact` on the MCP process. Per-call `mode=` always wins. Restart `agent-config-mcp` after catalog or handbook changes.
